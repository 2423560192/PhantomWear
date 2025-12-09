"""
导入聊天室违禁词的管理命令。

默认数据来源：
https://github.com/fwwdn/sensitive-lexicon/blob/master/SensitiveLexicon.txt
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Sequence, Set, Tuple
import unicodedata

import requests
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.chat.models import ChatForbiddenWord
from apps.chat.utils import invalidate_forbidden_words_cache


DEFAULT_SOURCE_PATH = (
    Path(__file__).resolve().parents[4] / "data" / "wechat_sensitive_words.txt"
)
DEFAULT_TIMEOUT = 15
WORD_SEPARATORS = re.compile(r"[,\t，；;]")


class Command(BaseCommand):
    help = "从公开词库或本地文件导入聊天室违禁词，支持去重、重激活与批量禁用。"

    def add_arguments(self, parser):
        parser.add_argument(
            "--source",
            default=str(DEFAULT_SOURCE_PATH),
            help="词库来源，可以是 HTTP(S) URL 或本地文件路径，默认使用本地 wechat_sensitive_words.txt。",
        )
        parser.add_argument(
            "--encoding",
            default="utf-8",
            help="读取本地文件时使用的编码，默认 utf-8。",
        )
        parser.add_argument(
            "--timeout",
            type=int,
            default=DEFAULT_TIMEOUT,
            help="下载远程词库的超时时间（秒），默认 15。",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="仅打印分析结果，不写入数据库。",
        )
        parser.add_argument(
            "--deactivate-missing",
            action="store_true",
            help="对不在来源词库中的现有词汇自动禁用。",
        )

    def handle(self, *args, **options):
        source = options["source"]
        encoding = options["encoding"]
        timeout = options["timeout"]
        dry_run = options["dry_run"]
        deactivate_missing = options["deactivate_missing"]

        content = self._load_source(source, encoding, timeout)
        extracted, stats = self._extract_words(content)

        if not extracted:
            raise CommandError("未能从提供的词库中提取任何有效词汇。")

        summary = self._sync_database(
            extracted,
            dry_run=dry_run,
            deactivate_missing=deactivate_missing,
        )

        self.stdout.write("=== 数据来源 ===")
        self.stdout.write(source)
        self.stdout.write("")

        self.stdout.write("=== 解析统计 ===")
        self.stdout.write(
            f"原始记录: {stats['raw_tokens']} | "
            f"有效词汇: {stats['accepted']} | "
            f"去重: {stats['deduplicated']} | "
            f"忽略(过长/空白): {stats['ignored']}"
        )
        self.stdout.write("")

        self.stdout.write("=== 数据库变更 ===")
        if dry_run:
            self.stdout.write("【Dry-Run】未对数据库做出更改。")
        self.stdout.write(
            f"新建: {summary['created']} | "
            f"重激活: {summary['reactivated']} | "
            f"保持启用: {summary['already_active']} | "
            f"禁用: {summary['deactivated_as_missing']}"
        )

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _load_source(self, source: str, encoding: str, timeout: int) -> str:
        if source.startswith(("http://", "https://")):
            try:
                response = requests.get(source, timeout=timeout)
                response.raise_for_status()
            except requests.RequestException as exc:
                raise CommandError(f"下载远程词库失败: {exc}") from exc
            if response.encoding:
                return response.text
            return response.content.decode("utf-8")

        path = Path(source).expanduser().resolve()
        if not path.exists():
            raise CommandError(f"本地文件不存在: {path}")

        try:
            return path.read_text(encoding=encoding)
        except OSError as exc:
            raise CommandError(f"读取本地文件失败: {exc}") from exc

    def _extract_words(self, content: str) -> Tuple[List[str], Dict[str, int]]:
        words: List[str] = []
        seen_normalized: Set[str] = set()

        max_length = ChatForbiddenWord._meta.get_field("word").max_length
        raw_tokens = 0
        ignored = 0
        deduplicated = 0

        for line in content.splitlines():
            stripped_line = line.strip().strip('"').strip("'")
            if not stripped_line or stripped_line.startswith("#"):
                continue

            for token in WORD_SEPARATORS.split(stripped_line) or [stripped_line]:
                candidate = token.strip().strip('"').strip("'")
                if not candidate:
                    continue

                raw_tokens += 1

                if len(candidate) > max_length:
                    ignored += 1
                    continue

                normalized = self._normalize_word(candidate)

                if normalized in seen_normalized:
                    deduplicated += 1
                    continue

                seen_normalized.add(normalized)
                words.append(candidate)

        stats = {
            "raw_tokens": raw_tokens,
            "accepted": len(words),
            "deduplicated": deduplicated,
            "ignored": ignored,
        }
        return words, stats

    def _sync_database(
        self,
        words: Sequence[str],
        *,
        dry_run: bool,
        deactivate_missing: bool,
    ) -> Dict[str, int]:
        existing_qs = ChatForbiddenWord.objects.all()
        existing_by_norm = {
            self._normalize_word(obj.word): obj for obj in existing_qs
        }
        now = timezone.now()

        to_create: List[str] = []
        to_reactivate: List[str] = []
        already_active: List[str] = []
        normalized_to_create: Set[str] = set()

        for word in words:
            normalized = self._normalize_word(word)
            existing_obj = existing_by_norm.get(normalized)
            if existing_obj is None:
                if normalized in normalized_to_create:
                    continue
                normalized_to_create.add(normalized)
                to_create.append(word)
                continue

            if existing_obj.is_active:
                already_active.append(existing_obj.word)
            else:
                to_reactivate.append(existing_obj.word)

        to_deactivate = []
        if deactivate_missing:
            desired_normalized = {self._normalize_word(word) for word in words}
            to_deactivate = [
                obj.word
                for obj in existing_qs
                if obj.is_active
                and self._normalize_word(obj.word) not in desired_normalized
            ]

        to_create, conflicting_existing = self._exclude_existing_conflicts(to_create)
        created_count = len(to_create)
        reactivated_count = len(to_reactivate)
        deactivated_count = len(to_deactivate)

        if dry_run:
            return {
                "created": created_count,
                "reactivated": reactivated_count,
                "already_active": len(already_active),
                "deactivated_as_missing": deactivated_count,
            }

        with transaction.atomic():
            if to_create:
                ChatForbiddenWord.objects.bulk_create(
                    [ChatForbiddenWord(word=word) for word in to_create],
                    batch_size=500,
                )

            if to_reactivate:
                ChatForbiddenWord.objects.filter(word__in=to_reactivate).update(
                    is_active=True,
                    updated_at=now,
                )

            if to_deactivate:
                ChatForbiddenWord.objects.filter(word__in=to_deactivate).update(
                    is_active=False,
                    updated_at=now,
                )

        if to_create or to_reactivate or to_deactivate:
            invalidate_forbidden_words_cache()

        summary = {
            "created": created_count,
            "reactivated": reactivated_count,
            "already_active": len(already_active),
            "deactivated_as_missing": deactivated_count,
        }

        if conflicting_existing:
            summary["created_conflicts"] = len(conflicting_existing)

        return summary

    def _exclude_existing_conflicts(
        self, candidates: Sequence[str]
    ) -> Tuple[List[str], Set[str]]:
        """
        基于数据库唯一约束再次过滤潜在重复，避免 MySQL collation 导致的重复键错误。
        """
        if not candidates:
            return [], set()

        existing_conflicts = list(
            ChatForbiddenWord.objects.filter(word__in=candidates).values_list(
                "word", flat=True
            )
        )

        if not existing_conflicts:
            return list(candidates), set()

        existing_conflicts_norm = {
            self._normalize_word(word) for word in existing_conflicts
        }

        filtered = [
            word
            for word in candidates
            if self._normalize_word(word) not in existing_conflicts_norm
        ]
        return filtered, set(existing_conflicts)

    @staticmethod
    def _normalize_word(word: str) -> str:
        """
        尽可能模拟数据库排序规则的大小写不敏感行为。
        """
        return unicodedata.normalize("NFKC", word).casefold()
