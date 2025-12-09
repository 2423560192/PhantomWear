# 聊天违禁词导入指南

## 数据来源

- 默认词库：[`fwwdn/sensitive-lexicon`](https://github.com/fwwdn/sensitive-lexicon/blob/master/SensitiveLexicon.txt)
- 命令会自动从该开源项目的 `SensitiveLexicon.txt` 下载词表，可通过 `--source` 参数替换为任意 HTTP(S) 链接或本地文件。

## 基本用法

```bash
# 从默认 GitHub 词库导入，自动去重并缓存
python manage.py import_forbidden_words

# 仅查看解析结果，不写数据库
python manage.py import_forbidden_words --dry-run

# 使用本地文件，并禁用不在新词库里的旧词
python manage.py import_forbidden_words --source ./data/custom_words.txt --deactivate-missing
```

### 参数说明

- `--source`: 词库来源（URL 或文件路径），默认使用 `SensitiveLexicon.txt`
- `--encoding`: 读取本地文件的编码，默认 `utf-8`
- `--timeout`: 下载远程词库的超时（秒），默认 15
- `--dry-run`: 只打印统计信息
- `--deactivate-missing`: 禁用所有未出现在新词库中的旧词

## 验证步骤

1. 运行命令（可先 `--dry-run` 查看统计数据）
2. 调用管理端接口 `GET /api/admin/chat/forbidden-words/`，确认新增词条
3. 运行已有聊天测试，确保违禁词检测仍然通过

```bash
python manage.py test apps.chat.tests.ChatMessageTests
```

如需快速检查缓存，可在 Django shell 中调用：

```bash
python manage.py shell
>>> from apps.chat.utils import get_active_forbidden_words
>>> len(get_active_forbidden_words())
```


