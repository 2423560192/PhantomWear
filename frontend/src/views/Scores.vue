<!--
  积分中心页面
  作用：管理用户的积分，包括充值、消费记录等
  功能：
  - 积分余额展示
  - 积分充值入口
  - 积分消费明细
  - 积分历史记录查询
  - 积分规则说明
-->
<template>
  <div class="scores-container">
    <!-- 页面标题区域 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">
          <span class="title-icon">💎</span>
          积分中心
        </h1>
        <p class="page-subtitle">充值积分，解锁更多AI创作能力</p>
      </div>
    </div>

    <!-- 积分摘要区域（仅登录用户可见） -->
    <div v-if="isAuthenticated || useMockData" class="section-card summary-section">
      <div class="section-header">
        <div class="section-title-wrapper">
          <h2 class="section-title">积分概览</h2>
        </div>
        <div class="header-actions">
          <el-button type="primary" @click="showHistoryDialog = true" class="history-btn">
            <el-icon><Document /></el-icon>
            查看明细
          </el-button>
          <el-button type="primary" link @click="fetchSummary" class="refresh-btn">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </div>
      
      <div class="summary-grid">
        <div class="stat-card stat-card-primary">
          <div class="stat-icon">💰</div>
          <div class="stat-content">
            <div class="stat-label">当前积分</div>
            <div class="stat-value">{{ summary.current_score.toLocaleString() }}</div>
          </div>
        </div>
        
        <div class="stat-card stat-card-success">
          <div class="stat-icon">📈</div>
          <div class="stat-content">
            <div class="stat-label">累计获得</div>
            <div class="stat-value">{{ summary.total_added.toLocaleString() }}</div>
          </div>
        </div>
        
        <div class="stat-card stat-card-warning">
          <div class="stat-icon">📉</div>
          <div class="stat-content">
            <div class="stat-label">累计消耗</div>
            <div class="stat-value">{{ summary.total_deducted.toLocaleString() }}</div>
          </div>
        </div>
        
        <div class="stat-card stat-card-info">
          <div class="stat-icon">📊</div>
          <div class="stat-content">
            <div class="stat-label">今日净变动</div>
            <div class="stat-value" :class="(summary.today_added - summary.today_deducted) >= 0 ? 'positive' : 'negative'">
              {{ (summary.today_added - summary.today_deducted) >= 0 ? '+' : '' }}{{ (summary.today_added - summary.today_deducted).toLocaleString() }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 充值套餐区域 -->
    <div class="section-card packages-section">
      <div class="section-header">
        <div class="section-title-wrapper">
          <h2 class="section-title">充值套餐</h2>
          <span class="section-badge">限时优惠</span>
        </div>
        <el-button type="primary" link @click="fetchPackages" class="refresh-btn">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
      
      <div class="packages-grid" v-loading="packagesLoading">
        <div 
          v-for="pkg in packages" 
          :key="pkg.id" 
          class="package-card"
          :class="{ 'recommended': isRecommended(pkg.id), 'popular': pkg.id === 'p5' }"
        >
          <div v-if="isRecommended(pkg.id)" class="recommended-badge">推荐</div>
          <div v-if="pkg.id === 'p5'" class="popular-badge">最受欢迎</div>
          
          <div class="package-header">
            <h3 class="package-name">{{ pkg.name }}</h3>
            <div class="package-score">
              <span class="score-value">{{ pkg.score }}</span>
              <span class="score-unit">积分</span>
            </div>
          </div>
          
          <div class="package-content">
            <div class="price-section">
              <span class="price-symbol">¥</span>
              <span class="price-value">{{ pkg.price }}</span>
            </div>
            
            <div class="bonus-section">
              <div v-if="getBonusPercent(pkg.id) > 0">
                <div class="bonus-badge">
                  <span class="bonus-icon">🎁</span>
                  <span class="bonus-text">赠送 {{ getBonusPercent(pkg.id) }}%</span>
                </div>
                <div class="bonus-detail">
                  实际获得 <span class="highlight">{{ Math.floor(pkg.score * (1 + getBonusPercent(pkg.id) / 100)) }}</span> 积分
                </div>
              </div>
              <div v-else class="standard-price">
                <span>标准价格</span>
              </div>
            </div>
            
            <el-button 
              type="primary" 
              :loading="creatingId === pkg.id" 
              @click="handleRecharge(pkg.id)"
              class="recharge-btn"
              :class="{ 'recommended-btn': isRecommended(pkg.id) }"
            >
              <span v-if="!creatingId || creatingId !== pkg.id">立即充值</span>
              <span v-else>处理中...</span>
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 未登录提示 -->
    <div v-if="!isAuthenticated && !useMockData" class="section-card">
      <el-alert
        title="提示"
        type="info"
        :closable="false"
        show-icon
      >
        <template #default>
          <span>您还未登录，<router-link to="/login" class="login-link">请先登录</router-link>以查看积分详情和历史记录。</span>
        </template>
      </el-alert>
    </div>

    <!-- 积分明细弹框 -->
    <el-dialog
      v-model="showHistoryDialog"
      title="积分明细"
      width="80%"
      :close-on-click-modal="false"
      class="history-dialog"
    >
      <div class="dialog-filter-actions">
        <el-select v-model="filters.feature" placeholder="功能类型" clearable class="filter-select">
          <el-option v-for="opt in featureOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DD"
          class="filter-date"
        />
        <el-button type="primary" @click="fetchHistory" class="query-btn">
          <el-icon><Search /></el-icon>
          查询
        </el-button>
      </div>

      <div class="dialog-table-wrapper">
        <el-table :data="records" v-loading="loading" class="history-table" stripe>
          <el-table-column prop="ts" label="时间" min-width="180" align="left">
            <template #default="{ row }">
              {{ formatTime(row.ts) }}
            </template>
          </el-table-column>
          <el-table-column prop="feature" label="功能类型" min-width="160" align="left">
            <template #default="{ row }">
              <el-tag :type="getFeatureTagType(row.feature)" size="small">
                {{ getFeatureLabel(row.feature) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="delta" label="变动" width="140" align="center">
            <template #default="{ row }">
              <span class="delta-value" :class="row.delta >= 0 ? 'positive' : 'negative'">
                {{ row.delta >= 0 ? '+' : '' }}{{ row.delta }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="before_score" label="变动前" width="130" align="center">
            <template #default="{ row }">
              <span class="score-cell">{{ row.before_score?.toLocaleString() || '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="after_score" label="变动后" width="130" align="center">
            <template #default="{ row }">
              <span class="score-cell">{{ row.after_score?.toLocaleString() || '-' }}</span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="dialog-pagination-wrapper">
        <el-pagination
          background
          layout="prev, pager, next, sizes, total"
          :total="total"
          :page-size="pageSize"
          :current-page="page"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
          :page-sizes="[10, 20, 50]"
        />
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
.scores-container {
  min-height: 100vh;
  background: transparent;
  padding: 1rem 1.5rem;
}

/* 页面标题 */
.page-header {
  margin-bottom: 1.25rem;
}

.header-content {
  text-align: center;
  color: var(--text-primary, #333);
}

.page-title {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 0.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  color: var(--text-primary, #333);
  text-shadow: 0 2px 10px rgba(255, 255, 255, 0.3);
}

.title-icon {
  font-size: 2rem;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.page-subtitle {
  font-size: 0.9rem;
  opacity: 0.8;
  font-weight: 300;
  color: var(--text-secondary, #666);
}

/* 卡片容器 */
.section-card {
  /* background: rgba(255, 255, 255, 0.95); */
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 1.25rem;
  margin-bottom: 1.25rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.section-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  /* border-bottom: 2px solid #dec71e; */
}

.section-title-wrapper {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.section-badge {
  background: linear-gradient(135deg, #ff6b6b, #ee5a6f);
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.8; }
}

.refresh-btn {
  color: #409eff;
}

.header-actions {
  display: flex;
  gap: 0.75rem;
  align-items: center;
}

.history-btn {
  padding: 0.4rem 1.25rem;
  font-size: 0.9rem;
}

/* 充值套餐网格 */
.packages-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 1rem;
}

.package-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 1rem;
  position: relative;
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  border: 2px solid transparent;
  overflow: hidden;
}

.package-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #667eea, #764ba2);
  transform: scaleX(0);
  transition: transform 0.3s ease;
}

.package-card:hover::before {
  transform: scaleX(1);
}

.package-card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 12px 40px rgba(102, 126, 234, 0.4);
  border-color: rgba(255, 255, 255, 0.5);
}

.package-card.recommended {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: 2px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
}

.package-card.recommended::before {
  transform: scaleX(1);
  background: linear-gradient(90deg, #667eea, #764ba2);
}

.package-card.popular {
  border: 3px solid #ffd700;
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.3);
}

.recommended-badge {
  position: absolute;
  top: -5px;
  right: 15px;
  background: linear-gradient(135deg, #ff6b6b, #ee5a6f);
  color: white;
  padding: 0.35rem 0.75rem;
  border-radius: 0 0 8px 8px;
  font-size: 0.65rem;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.4);
}

.popular-badge {
  position: absolute;
  top: 8px;
  left: 8px;
  background: linear-gradient(135deg, #ffd700, #ffed4e);
  color: #333;
  padding: 0.3rem 0.6rem;
  border-radius: 16px;
  font-size: 0.65rem;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(255, 215, 0, 0.5);
}

.package-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.package-name {
  font-size: 1rem;
  font-weight: 600;
  color: #ffffff;
  margin: 0;
}

.package-score {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.score-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #ffffff;
  line-height: 1;
}

.score-unit {
  font-size: 0.65rem;
  color: rgba(255, 255, 255, 0.8);
  margin-top: 0.15rem;
}

.package-content {
  text-align: center;
}

.price-section {
  margin-bottom: 1rem;
}

.price-symbol {
  font-size: 1rem;
  color: #ffffff;
  font-weight: 600;
  vertical-align: top;
}

.price-value {
  font-size: 2rem;
  font-weight: 700;
  color: #ffffff;
  line-height: 1;
}

.bonus-section {
  margin: 0.75rem 0;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(10px);
  min-height: 3.5rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

.bonus-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.bonus-icon {
  font-size: 1rem;
}

.bonus-text {
  font-weight: 600;
  color: #ffd700;
  font-size: 0.8rem;
}

.bonus-detail {
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.9);
}

.highlight {
  color: #ffd700;
  font-weight: 700;
}

.standard-price {
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.9rem;
  text-align: center;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.recharge-btn {
  width: 100%;
  margin-top: 0.75rem;
  padding: 0.6rem;
  font-size: 0.9rem;
  font-weight: 600;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.95);
  color: #667eea;
  border: 2px solid rgba(255, 255, 255, 0.5);
  transition: all 0.3s ease;
}

.recharge-btn:hover {
  transform: translateY(-2px);
  background: #ffffff;
  box-shadow: 0 8px 20px rgba(255, 255, 255, 0.4);
  color: #764ba2;
}

.recommended-btn {
  background: rgba(255, 255, 255, 0.95);
  color: #667eea;
  border: 2px solid rgba(255, 255, 255, 0.5);
}

.recommended-btn:hover {
  background: #ffffff;
  color: #764ba2;
  box-shadow: 0 8px 20px rgba(255, 255, 255, 0.4);
}

/* 积分概览 */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1rem;
}

.stat-card {
  border-radius: 12px;
  padding: 1rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: all 0.3s ease;
  border-left: 4px solid;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.1;
  background: radial-gradient(circle at top right, rgba(255, 255, 255, 0.3), transparent 70%);
  pointer-events: none;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.stat-card-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-left-color: #5a67d8;
  color: #ffffff;
}

.stat-card-primary .stat-label {
  color: rgba(255, 255, 255, 0.9);
}

.stat-card-primary .stat-value {
  color: #ffffff;
}

.stat-card-success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  border-left-color: #10b981;
  color: #ffffff;
}

.stat-card-success .stat-label {
  color: rgba(255, 255, 255, 0.9);
}

.stat-card-success .stat-value {
  color: #ffffff;
}

.stat-card-warning {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border-left-color: #f56565;
  color: #ffffff;
}

.stat-card-warning .stat-label {
  color: rgba(255, 255, 255, 0.9);
}

.stat-card-warning .stat-value {
  color: #ffffff;
}

.stat-card-info {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-left-color: #3b82f6;
  color: #ffffff;
}

.stat-card-info .stat-label {
  color: rgba(255, 255, 255, 0.9);
}

.stat-card-info .stat-value {
  color: #ffffff;
}

.stat-card-info .stat-value.positive {
  color: #10b981;
}

.stat-card-info .stat-value.negative {
  color: #fbbf24;
}

.stat-icon {
  font-size: 2.25rem;
  line-height: 1;
  position: relative;
  z-index: 1;
}

.stat-content {
  flex: 1;
  position: relative;
  z-index: 1;
}

.stat-label {
  font-size: 0.8rem;
  color: #666;
  margin-bottom: 0.35rem;
}

.stat-value {
  font-size: 1.4rem;
  font-weight: 700;
  color: #333;
}

.stat-value.positive {
  color: #67c23a;
}

.stat-value.negative {
  color: #f56c6c;
}

/* 积分明细 */
.filter-actions {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  flex-wrap: wrap;
}

.filter-select {
  width: 180px;
}

.filter-date {
  width: 280px;
}

.query-btn {
  padding: 0.5rem 1.5rem;
}

.table-wrapper {
  margin-top: 1rem;
}

.history-table {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

/* 表格头部样式 */
:deep(.history-table .el-table__header-wrapper) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

:deep(.history-table .el-table__header th) {
  background: transparent !important;
  color: white !important;
  font-weight: 600;
  border-bottom: 2px solid rgba(255, 255, 255, 0.2);
  padding: 1rem 0;
}

:deep(.history-table .el-table__header th .cell) {
  color: white;
  font-weight: 600;
  text-align: inherit;
}

/* 表格行样式 */
:deep(.history-table .el-table__body tr) {
  transition: all 0.3s ease;
}

:deep(.history-table .el-table__body tr:hover) {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
  transform: scale(1.01);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
}

/* 条纹行样式 */
:deep(.history-table .el-table__body tr.el-table__row--striped) {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.02) 100%);
}

:deep(.history-table .el-table__body tr.el-table__row--striped:hover) {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.08) 100%) !important;
}

/* 表格单元格样式 */
:deep(.history-table .el-table__body td) {
  border-bottom: 1px solid rgba(102, 126, 234, 0.1);
  padding: 1rem 0;
}

/* 表格边框 */
:deep(.history-table .el-table__inner-wrapper::before) {
  display: none;
}

:deep(.history-table .el-table__border-column-patch) {
  display: none;
}

.delta-value {
  font-weight: 700;
  font-size: 1.1rem;
  padding: 0.25rem 0.75rem;
  border-radius: 6px;
  display: inline-block;
  transition: all 0.3s ease;
}

.delta-value.positive {
  color: #11998e;
  background: linear-gradient(135deg, rgba(17, 153, 142, 0.1) 0%, rgba(56, 239, 125, 0.1) 100%);
  border: 1px solid rgba(17, 153, 142, 0.3);
}

.delta-value.positive:hover {
  background: linear-gradient(135deg, rgba(17, 153, 142, 0.2) 0%, rgba(56, 239, 125, 0.2) 100%);
  transform: scale(1.05);
}

.delta-value.negative {
  color: #f5576c;
  background: linear-gradient(135deg, rgba(245, 87, 108, 0.1) 0%, rgba(240, 147, 251, 0.1) 100%);
  border: 1px solid rgba(245, 87, 108, 0.3);
}

.delta-value.negative:hover {
  background: linear-gradient(135deg, rgba(245, 87, 108, 0.2) 0%, rgba(240, 147, 251, 0.2) 100%);
  transform: scale(1.05);
}

.score-cell {
  font-weight: 500;
  color: #333;
  font-size: 0.95rem;
}

/* 功能标签样式增强 */
:deep(.history-table .el-tag) {
  border-radius: 6px;
  font-weight: 500;
  padding: 0.25rem 0.75rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

:deep(.history-table .el-tag:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

/* 不同类型标签的自定义颜色 */
:deep(.history-table .el-tag.el-tag--success) {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  border-color: transparent;
  color: white;
}

:deep(.history-table .el-tag.el-tag--info) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-color: transparent;
  color: white;
}

:deep(.history-table .el-tag.el-tag--warning) {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border-color: transparent;
  color: white;
}

:deep(.history-table .el-tag.el-tag--danger) {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  border-color: transparent;
  color: white;
}

.pagination-wrapper {
  margin-top: 1.5rem;
  display: flex;
  justify-content: flex-end;
}

.login-link {
  color: #409eff;
  text-decoration: none;
  font-weight: 600;
}

.login-link:hover {
  text-decoration: underline;
}

/* 积分明细弹框 */
.dialog-filter-actions {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 1.5rem;
}

.dialog-table-wrapper {
  margin-top: 1rem;
  max-height: 60vh;
  overflow-y: auto;
}

.dialog-pagination-wrapper {
  margin-top: 1.5rem;
  display: flex;
  justify-content: flex-end;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .scores-container {
    padding: 1rem;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .packages-grid {
    grid-template-columns: 1fr;
  }
  
  .summary-grid {
    grid-template-columns: 1fr;
  }
  
  .filter-actions {
    flex-direction: column;
    width: 100%;
  }
  
  .filter-select,
  .filter-date {
    width: 100%;
  }
  
  .query-btn {
    width: 100%;
  }
  
  .header-actions {
    flex-direction: column;
    width: 100%;
  }
  
  .history-btn {
    width: 100%;
  }
  
  .dialog-filter-actions {
    flex-direction: column;
  }
  
  .dialog-filter-actions .filter-select,
  .dialog-filter-actions .filter-date {
    width: 100%;
  }
  
  .dialog-filter-actions .query-btn {
    width: 100%;
  }
  
  :deep(.history-dialog) {
    width: 95% !important;
  }
}
</style>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Search, Document } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const isAuthenticated = computed(() => userStore.isAuthenticated)

// 是否使用模拟数据（用于预览效果）
const useMockData = ref(true)

const packages = ref([])
const packagesLoading = ref(false)
const creatingId = ref('')

const summary = reactive({
  current_score: 0,
  total_added: 0,
  total_deducted: 0,
  today_added: 0,
  today_deducted: 0
})

const records = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const filters = reactive({
  feature: ''
})
const dateRange = ref([])
const showHistoryDialog = ref(false)

// 监听登录状态变化
watch(isAuthenticated, (newVal) => {
  if (newVal) {
    // 用户登录后，加载积分数据
    useMockData.value = false
    fetchSummary()
  }
})

// 监听弹框打开，自动加载数据
watch(showHistoryDialog, (newVal) => {
  if (newVal) {
    fetchHistory()
  }
})

const featureOptions = [
  { value: 'RECHARGE', label: '账户充值' },
  { value: 'EXTRACT', label: '普通版提取' },
  { value: 'PREMIUM_EXTRACT', label: '进阶版提取' },
  { value: 'WORKFLOW_EXTRACT', label: '增强版提取' },
  { value: 'MULTI_MODAL_EXTRACT', label: '多模态提取' },
  { value: 'WORKFLOW_SEAMLESS', label: 'AI接回位' },
  { value: 'VECTORIZE', label: 'AI矢量化' },
  { value: 'REPAINT', label: 'AI重绘' },
  { value: 'REFUND', label: '积分退款' },
  { value: 'BONUS', label: '积分奖励' },
  { value: 'MANUAL_ADD', label: '手动添加' },
  { value: 'DB_EDIT', label: '数据库调整' },
  { value: 'PURCHASE', label: '作品购买' },
  { value: 'EARNINGS', label: '作品收益' }
]

// 模拟数据
const mockPackages = [
  { id: 'p1', name: '基础套餐', price: 10, score: 100 },
  { id: 'p2', name: '标准套餐', price: 50, score: 550 },
  { id: 'p3', name: '超值套餐', price: 100, score: 1200 },
  { id: 'p4', name: '豪华套餐', price: 200, score: 2600 },
  { id: 'p5', name: '至尊套餐', price: 500, score: 7000 },
  { id: 'p6', name: '旗舰套餐', price: 1000, score: 15000 },
  { id: 'p7', name: '钻石套餐', price: 2000, score: 32000 },
  { id: 'p8', name: '王者套餐', price: 5000, score: 85000 },
  { id: 'p9', name: '无限套餐', price: 10000, score: 195000 }
]

const mockSummary = {
  current_score: 12580,
  total_added: 25600,
  total_deducted: 13020,
  today_added: 500,
  today_deducted: 120
}

const mockRecords = [
  { ts: '2024-01-15 14:30:25', feature: 'RECHARGE', delta: 1000, before_score: 11580, after_score: 12580, extra: '充值套餐：超值套餐' },
  { ts: '2024-01-15 10:15:42', feature: 'WORKFLOW_EXTRACT', delta: -50, before_score: 11630, after_score: 11580, extra: '作品ID: 12345' },
  { ts: '2024-01-14 16:22:18', feature: 'VECTORIZE', delta: -30, before_score: 11660, after_score: 11630, extra: '作品ID: 12344' },
  { ts: '2024-01-14 09:05:33', feature: 'RECHARGE', delta: 500, before_score: 11160, after_score: 11660, extra: '充值套餐：标准套餐' },
  { ts: '2024-01-13 20:18:55', feature: 'PREMIUM_EXTRACT', delta: -20, before_score: 11180, after_score: 11160, extra: '作品ID: 12343' },
  { ts: '2024-01-13 15:42:11', feature: 'REPAINT', delta: -40, before_score: 11220, after_score: 11180, extra: '作品ID: 12342' },
  { ts: '2024-01-12 11:30:07', feature: 'EARNINGS', delta: 200, before_score: 11020, after_score: 11220, extra: '作品ID: 12341 收益' },
  { ts: '2024-01-12 08:15:29', feature: 'WORKFLOW_SEAMLESS', delta: -60, before_score: 11080, after_score: 11020, extra: '作品ID: 12340' },
  { ts: '2024-01-11 19:45:52', feature: 'RECHARGE', delta: 2000, before_score: 9080, after_score: 11080, extra: '充值套餐：豪华套餐' },
  { ts: '2024-01-11 14:20:16', feature: 'EXTRACT', delta: -10, before_score: 9090, after_score: 9080, extra: '作品ID: 12339' },
  { ts: '2024-01-10 16:55:38', feature: 'BONUS', delta: 100, before_score: 8990, after_score: 9090, extra: '新用户奖励' },
  { ts: '2024-01-10 10:30:22', feature: 'PURCHASE', delta: -150, before_score: 9140, after_score: 8990, extra: '购买作品ID: 12338' },
  { ts: '2024-01-09 18:12:45', feature: 'VECTORIZE', delta: -30, before_score: 9170, after_score: 9140, extra: '作品ID: 12337' },
  { ts: '2024-01-09 13:25:19', feature: 'EARNINGS', delta: 300, before_score: 8870, after_score: 9170, extra: '作品ID: 12336 收益' },
  { ts: '2024-01-08 09:40:33', feature: 'WORKFLOW_EXTRACT', delta: -50, before_score: 8920, after_score: 8870, extra: '作品ID: 12335' }
]


function formatTime(ts) {
  if (!ts) return ''
  try {
    // 如果是已经是格式化的字符串（如 "2024-01-15 14:30:25"），直接返回
    if (typeof ts === 'string' && /^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$/.test(ts)) {
      return ts
    }
    // 解析 ISO 时间戳
    const date = new Date(ts)
    if (isNaN(date.getTime())) return ts
    
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const seconds = String(date.getSeconds()).padStart(2, '0')
    
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
  } catch {
    return ts
  }
}

function getFeatureLabel(feature) {
  if (feature === 'COMPREHENSIVE_EXTRACT') {
    // 兼容旧的综合版编码，统一显示为“多模态提取”
    return '多模态提取'
  }
  const option = featureOptions.find(opt => opt.value === feature)
  return option ? option.label : feature
}

function getFeatureTagType(feature) {
  const typeMap = {
    RECHARGE: 'success',
    EARNINGS: 'success',
    BONUS: 'success',
    REFUND: 'success',
    EXTRACT: 'info',
    PREMIUM_EXTRACT: 'info',
    WORKFLOW_EXTRACT: 'warning',
    MULTI_MODAL_EXTRACT: 'warning',
    COMPREHENSIVE_EXTRACT: 'warning', // 旧综合版，多模态提取旧编码
    WORKFLOW_SEAMLESS: 'warning',
    VECTORIZE: 'warning',
    REPAINT: 'warning',
    PURCHASE: 'danger',
    MANUAL_ADD: '',
    DB_EDIT: ''
  }
  return typeMap[feature] || ''
}

async function fetchSummary() {
  if (useMockData.value) {
    Object.assign(summary, mockSummary)
    return
  }
  
  try {
    const res = await api.get('/scores/summary/')
    if (res.data?.success) {
      Object.assign(summary, res.data.data || {})
    }
  } catch (error) {
    console.error('获取积分摘要失败', error)
  }
}

async function fetchHistory() {
  if (useMockData.value) {
    loading.value = true
    setTimeout(() => {
      records.value = mockRecords
      total.value = mockRecords.length
      loading.value = false
    }, 500)
    return
  }
  
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    if (filters.feature) params.feature = filters.feature
    if (dateRange.value?.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await api.get('/scores/history/', { params })
    if (res.data?.success) {
      records.value = res.data.data.records
      total.value = res.data.data.total
    }
  } catch (error) {
    console.error('获取积分历史失败', error)
  } finally {
    loading.value = false
  }
}

function handlePageChange(newPage) {
  page.value = newPage
  fetchHistory()
}

function handleSizeChange(newSize) {
  pageSize.value = newSize
  page.value = 1
  fetchHistory()
}

// 充值相关函数
async function fetchPackages() {
  packagesLoading.value = true
  try {
    const res = await api.get('/payments/packages/')
    if (res.data?.success) {
      packages.value = res.data.data || []
    } else {
      ElMessage.error(res.data?.message || '获取充值套餐失败')
      packages.value = []
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取充值套餐失败')
    packages.value = []
  } finally {
    packagesLoading.value = false
  }
}

function isRecommended(packageId) {
  // 推荐套餐：p3, p4, p5
  return ['p3', 'p4', 'p5'].includes(packageId)
}

function getBonusPercent(packageId) {
  // 根据套餐ID计算赠送百分比
  const bonusMap = {
    'p3': 10,
    'p4': 20,
    'p5': 30,
    'p6': 40,
    'p7': 50,
    'p8': 70,
    'p9': 95
  }
  return bonusMap[packageId] || 0
}

async function handleRecharge(packageId) {
  // 检查是否登录
  if (!isAuthenticated.value && !useMockData.value) {
    ElMessageBox.confirm(
      '充值需要先登录，是否前往登录页面？',
      '提示',
      {
        confirmButtonText: '去登录',
        cancelButtonText: '取消',
        type: 'warning'
      }
    ).then(() => {
      router.push({ name: 'Login', query: { redirect: router.currentRoute.value.fullPath } })
    }).catch(() => {})
    return
  }

  if (useMockData.value) {
    ElMessage.success('模拟充值：已创建订单（演示模式）')
    return
  }

  creatingId.value = packageId
  try {
    const res = await api.post('/payments/create/', { package_id: packageId })
    if (res.data?.success) {
      const url = res.data.data.payment_url
      const amount = res.data.data.amount
      const score = res.data.data.score
      await ElMessageBox.confirm(
        `即将打开支付页面，请完成支付后返回。订单金额 ¥${amount}，可获得 ${score} 积分。`,
        '确认充值',
        {
          confirmButtonText: '继续',
          cancelButtonText: '取消',
          type: 'info'
        }
      )
      window.open(url, '_blank')
    } else {
      ElMessage.error(res.data?.message || '创建订单失败')
    }
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '创建订单失败')
  } finally {
    creatingId.value = ''
  }
}

onMounted(() => {
  fetchPackages()
  if (isAuthenticated.value) {
    useMockData.value = false
    fetchSummary()
  } else {
    // 未登录时使用模拟数据
    fetchSummary()
  }
})
</script>


