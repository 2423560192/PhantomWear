<template>
  <div class="ai-feature">
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-2">
      <!-- 左侧：图片上传和基础配置 -->
      <div class="lg:col-span-3 flex flex-col gap-2 h-[calc(100vh-152px)]">
        <!-- 功能标题 - 放在左侧区域上方 -->
    <AIFeatureHeader
      :title="'AI重绘'"
      :description="'基于扩散模型智能算法生成高保真图像的智能AI重绘。'"
      :icon="Picture"
      :cost-tag="''"
      :tooltip="'建议使用 2000px 以上高清原图，可选择 Quality（画质）或 Fidelity（高还原）预设，并灵活调整阶段参数。'"
      variant="default"
      class="compact-header flex-shrink-0"
    />
        
        <div class="glass-card p-3 rounded-xl flex-1 overflow-y-auto upload-scroll-area min-h-0">
          <div class="space-y-3">
            <ImageUploadBox 
              v-model="file"
              @change="handleFileChange"
            />

            <el-alert
              title="低于 2000px 的图片可能导致细节缺失，建议使用高清原图并保留足够纹理。"
              type="info"
              :closable="false"
              show-icon
            />
              
            <!-- 分辨率信息显示 -->
            <div v-if="imageResolution.originalWidth > 0 && imageResolution.originalHeight > 0" class="resolution-info mt-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <div class="text-sm space-y-2">
                <div class="flex items-center justify-between">
                  <span class="text-gray-600 dark:text-gray-400">处理前分辨率：</span>
                  <span class="font-medium text-gray-900 dark:text-gray-100">
                    {{ imageResolution.originalWidth }} × {{ imageResolution.originalHeight }} px
                  </span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-gray-600 dark:text-gray-400">处理后分辨率：</span>
                  <span class="font-medium text-blue-600 dark:text-blue-400">
                    {{ imageResolution.outputWidth }} × {{ imageResolution.outputHeight }} px
                  </span>
                </div>
                <div class="flex items-center justify-between text-xs text-gray-500 dark:text-gray-500">
                  <span>输入像素：</span>
                  <span>{{ (imageResolution.originalWidth * imageResolution.originalHeight / 1e6).toFixed(2) }} 百万像素</span>
                </div>
                <div class="flex items-center justify-between text-xs text-gray-500 dark:text-gray-500">
                  <span>输出像素：</span>
                  <span>{{ (imageResolution.outputWidth * imageResolution.outputHeight / 1e6).toFixed(2) }} 百万像素</span>
                </div>
                <div v-if="imageResolution.outputWidth * imageResolution.outputHeight / 1e6 > 10" class="text-xs text-orange-500 dark:text-orange-400 mt-1">
                  注意：输出范围不超出 10 百万像素
                </div>
              </div>
            </div>
              
            <div class="panel-switch mt-4">
              <button
                v-for="panel in panelOptions"
                :key="panel.value"
                class="panel-switch-button"
                :class="{ active: activePanel === panel.value }"
                @click="activePanel = panel.value"
              >
                {{ panel.label }}
              </button>
            </div>

            <div class="panel-content mt-4">
              <el-form
                v-if="activePanel === 'basic'"
                :model="form"
                label-position="top"
                class="repaint-form"
              >
                <div class="form-section">
                  <div class="section-header">
                    <div class="flex items-center justify-between mb-1">
                    <h4>基础配置</h4>
                      <el-tag 
                        size="small" 
                        effect="plain"
                        class="cost-tag-inline text-xs py-0.5 px-2 bg-gray-100 dark:bg-gray-800 text-black border-gray-300 dark:border-gray-600 rounded-full"
                      >
                        消耗: 20积分
                      </el-tag>
                    </div>
                    <p>描述任务并选择模型 / 风格 / 出图类型</p>
                  </div>
                  <el-form-item label="提示词（直接指导AI重绘）">
                  <el-input
                    class="prompt-input"
                      v-model="form.prompt"
                      type="textarea"
                      :rows="3"
                      placeholder="示例：保持原皮肤质感，突出光感与镜头景深"
                    />
                  </el-form-item>
                  <div class="mt-4 flex flex-col gap-3 lg:flex-row lg:flex-wrap lg:gap-4 checkbox-row">
                    <el-checkbox v-model="form.enablePromptEnhancer">
                      启动·图像提示词生成器
                    </el-checkbox>
                    <el-checkbox v-model="form.enableImagePrompt">
                      启动·图像AI重绘
                    </el-checkbox>
                  </div>
                  <div class="mt-4">
                    <el-form-item label="重绘风格·选项">
                      <el-select v-model="form.stylePreset">
                        <el-option
                          v-for="item in styleOptions"
                          :key="item.value"
                          :label="item.label"
                          :value="item.value"
                        />
                      </el-select>
                    </el-form-item>
                  </div>
                  <el-form-item label="重绘模型（模型可随时切换）">
                    <el-select v-model="form.modelVariant">
                      <el-option
                        v-for="item in modelOptions"
                        :key="item.value"
                        :label="item.label"
                        :value="item.value"
                      />
                    </el-select>
                  </el-form-item>
                </div>
              </el-form>

              <div v-else-if="activePanel === 'dimensions'" class="advanced-params-section">
                <div class="param-category">
                  <h5 class="param-category-title">尺寸与力度</h5>
                  <div class="param-category-content slider-category">
                    <div class="slider-group">
                    <div class="slider-label">
                      <span>高精尺寸（倍数）</span>
                      <el-tooltip :content="getHelpText('upscale')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <el-slider v-model="form.upscale" :min="1" :max="10" :step="0.1" />
                      <el-input-number
                        v-model="form.upscale"
                        :min="1"
                        :max="10"
                        :step="0.1"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>

                    <div class="slider-group">
                    <div class="slider-label">
                      <span>重绘步数</span>
                      <el-tooltip :content="getHelpText('steps')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <el-slider v-model="form.steps" :min="10" :max="200" :step="1" />
                      <el-input-number
                        v-model="form.steps"
                        :min="10"
                        :max="200"
                        :step="1"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>

                    <div class="slider-group">
                    <div class="slider-label">
                      <span>重绘强度（Text Guidance Scale）</span>
                      <el-tooltip :content="getHelpText('sCfg')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <el-slider v-model="form.sCfg" :min="1" :max="15" :step="0.1" />
                      <el-input-number
                        v-model="form.sCfg"
                        :min="1"
                        :max="15"
                        :step="0.1"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>

                    <div class="slider-group">
                    <div class="slider-label">
                      <span>种子</span>
                      <el-tooltip :content="getHelpText('seed')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <el-slider 
                        v-model="form.seed" 
                        :min="1" 
                        :max="2147483647" 
                        :step="1"
                        :disabled="form.useRandomSeed"
                        :show-tooltip="false"
                      />
                      <div class="seed-control-group">
                        <el-input-number
                          v-model="form.seed"
                          :min="1"
                          :max="2147483647"
                          :disabled="form.useRandomSeed"
                          controls-position="right"
                          :placeholder="seedDisplay"
                          size="small"
                          class="slider-input"
                        />
                        <div class="seed-actions">
                          <el-checkbox v-model="form.useRandomSeed" size="small">随机种子</el-checkbox>
                          <el-button size="small" text class="seed-regenerate-btn" @click="handleRandomSeed">
                            <span>重新生成</span>
                          </el-button>
                        </div>
                      </div>
                    </div>

                    <div class="slider-group">
                    <div class="slider-label">
                      <span>第一阶段重绘强度</span>
                      <el-tooltip :content="getHelpText('sStage1')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <el-slider v-model="form.sStage1" :min="-1" :max="6" :step="0.5" />
                      <el-input-number
                        v-model="form.sStage1"
                        :min="-1"
                        :max="6"
                        :step="0.5"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>

                    <div class="slider-group">
                    <div class="slider-label">
                      <span>第二阶段重绘强度</span>
                      <el-tooltip :content="getHelpText('sStage2')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <el-slider v-model="form.sStage2" :min="0" :max="1" :step="0.01" />
                      <el-input-number
                        v-model="form.sStage2"
                        :min="0"
                        :max="1"
                        :step="0.01"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>
                  </div>
                </div>
              </div>

              <div v-else-if="activePanel === 'sampling'" class="advanced-params-section">
                <div class="param-category">
                  <h5 class="param-category-title">采样与模型</h5>
                  <div class="param-category-content">
                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">取样器</span>
                      <el-tooltip :content="getHelpText('sampler')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in samplerOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.sampler === option.value }"
                          @click="form.sampler = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">参数预设</span>
                      <el-tooltip :content="getHelpText('paramPreset')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in paramPresetOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.paramPreset === option.value }"
                          @click="handlePresetChange(option.value)"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">模型选择</span>
                      <el-tooltip :content="getHelpText('modelSelect')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in modelSelectOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.modelSelect === option.value }"
                          @click="form.modelSelect = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">S-抖动器</span>
                      <el-tooltip :content="getHelpText('sChurn')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in sChurnOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.sChurn === option.value }"
                          @click="form.sChurn = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">S-噪点</span>
                      <el-tooltip :content="getHelpText('sNoise')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in sNoiseOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.sNoise === option.value }"
                          @click="form.sNoise = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div v-else-if="activePanel === 'output'" class="advanced-params-section">
                <div class="param-category">
                  <h5 class="param-category-title">输出与类型</h5>
                  <div class="param-category-content">
                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">快速出图类型</span>
                      <el-tooltip :content="getHelpText('outputMode')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in outputModeOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.outputMode === option.value }"
                          @click="form.outputMode = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">扩散数据类型</span>
                      <el-tooltip :content="getHelpText('diffDtype')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in diffDtypeOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.diffDtype === option.value }"
                          @click="form.diffDtype = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">自动编码器数据类型</span>
                      <el-tooltip :content="getHelpText('aeDtype')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in aeDtypeOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.aeDtype === option.value }"
                          @click="form.aeDtype = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">颜色修复类型</span>
                      <el-tooltip :content="getHelpText('colorFix')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          v-for="option in colorFixOptions"
                          :key="option.value"
                          class="param-button"
                          :class="{ active: form.colorFix === option.value }"
                          @click="form.colorFix = option.value"
                        >
                          {{ option.label }}
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div v-else-if="activePanel === 'advanced'" class="advanced-params-section">
                <div class="param-category">
                  <h5 class="param-category-title">高级选项</h5>
                  <div class="param-category-content">
                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">线性 CFG</span>
                      <el-tooltip :content="getHelpText('linearCfg')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          class="param-button toggle-button"
                          :class="{ active: form.linearCfg }"
                          @click="form.linearCfg = !form.linearCfg"
                        >
                          {{ form.linearCfg ? '开启' : '关闭' }}
                        </button>
                      </div>
                    </div>

                    <div class="param-group">
                    <div class="param-header">
                      <span class="param-title">线性的阶段2引导</span>
                      <el-tooltip :content="getHelpText('linearStage2')" placement="top">
                        <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                      <div class="button-group">
                        <button
                          class="param-button toggle-button"
                          :class="{ active: form.linearStage2 }"
                          @click="form.linearStage2 = !form.linearStage2"
                        >
                          {{ form.linearStage2 ? '开启' : '关闭' }}
                        </button>
                      </div>
                    </div>

                    <div class="slider-group">
                      <div class="slider-label">
                        <span>CFG 起始值</span>
                        <el-tooltip :content="getHelpText('cfgStart')" placement="top">
                          <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </div>
                      <el-slider v-model="form.cfgStart" :min="1" :max="9" :step="0.5" />
                      <el-input-number
                        v-model="form.cfgStart"
                        :min="1"
                        :max="9"
                        :step="0.5"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>

                    <div class="slider-group">
                      <div class="slider-label">
                        <span>阶段2起始值</span>
                        <el-tooltip :content="getHelpText('stage2Start')" placement="top">
                          <el-icon class="param-help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </div>
                      <el-slider v-model="form.stage2Start" :min="0" :max="1" :step="0.05" />
                      <el-input-number
                        v-model="form.stage2Start"
                        :min="0"
                        :max="1"
                        :step="0.05"
                        size="small"
                        controls-position="right"
                        class="slider-input"
                      />
                    </div>
                  </div>
                </div>
              </div>

              <div v-else-if="activePanel === 'prompt'" class="advanced-params-section">
                <div class="param-category">
                  <h5 class="param-category-title">提示词配置</h5>
                  <div class="param-category-content">
                    <el-form :model="form" label-position="top" class="repaint-form prompt-panel-form">
                      <el-form-item label="任务描述（用于生成主提示词）" class="compact-form-item">
                        <el-input
                          type="textarea"
                          v-model="form.jobNote"
                          rows="3"
                          maxlength="500"
                          show-word-limit
                          placeholder="描述任务目标和输出要求"
                        />
                      </el-form-item>
                      <el-form-item label="图像提示" class="compact-form-item">
                        <el-input
                          v-model="form.imageHint"
                          type="textarea"
                          rows="3"
                          placeholder="替换/补充在图中想要的构图、姿态、材质等"
                        />
                      </el-form-item>
                      <el-form-item label="正向提示词" class="compact-form-item">
                        <el-input
                          v-model="form.positivePrompt"
                          type="textarea"
                          rows="5"
                        />
                      </el-form-item>
                      <el-form-item label="反向提示词" class="compact-form-item">
                        <el-input
                          v-model="form.negativePrompt"
                          type="textarea"
                          rows="5"
                        />
                      </el-form-item>
                      <el-form-item label="LLaVA 描述" class="compact-form-item">
                        <el-input
                          v-model="form.llavaQuestion"
                          type="textarea"
                          rows="3"
                        />
                      </el-form-item>
                    </el-form>
                  </div>
                </div>
              </div>
            </div>

            <div class="flex flex-col gap-3 button-stack">
              <el-button
                type="primary"
                size="default"
                :loading="loading"
                :disabled="!file"
                @click="handleSubmit"
                class="modern-submit-btn w-full"
              >
                <span class="flex items-center gap-2 justify-center">
                  <el-icon><MagicStick /></el-icon>
                  开始重绘
                </span>
              </el-button>
              <el-button
                text
                @click="handlePresetReset"
                class="reset-btn w-full"
              >
                <span>重新设置</span>
              </el-button>
            </div>
            
            <ProcessingLogs :logs="logs" />
          </div>
          </div>
        </div>
        
        <!-- 中间：重绘结果 -->
        <div class="lg:col-span-9 h-[calc(100vh-152px)]">
          <div class="glass-card p-3 rounded-xl h-full overflow-y-auto upload-scroll-area relative">
            <div class="flex flex-col h-full">
              <div class="flex items-center justify-between mb-3 relative z-30 flex-shrink-0">
                <h3 class="text-lg font-medium">重绘结果</h3>
                <div class="flex items-center gap-2">
                <el-tag v-if="activeResultMeta?.format" type="success" effect="plain">
                  {{ activeResultMeta.format.toUpperCase() }}
                </el-tag>
                  <el-button 
                    text 
                    @click="showHistoryDrawer = !showHistoryDrawer"
                    class="history-trigger-btn"
                    v-if="!showHistoryDrawer"
                  >
                    <span class="flex items-center gap-1">
                      <el-icon><Document /></el-icon>
                      历史记录
                    </span>
                  </el-button>
                </div>
              </div>
              
              <div
                v-if="!result && !loading && !selectedHistoryItem"
                class="flex-1 flex flex-col items-center justify-center text-center p-8"
              >
                <el-icon :size="48" class="text-white mb-4"><Picture /></el-icon>
                <p class="text-white font-medium">上传图片并配置参数后即可获得高清重绘结果</p>
                <p class="text-sm text-white/80 mt-2">或从右侧历史记录中选择结果查看 / 下载</p>
              </div>
            
            <div
              v-if="loading"
              class="flex-1 flex items-center justify-center py-10"
            >
              <ProcessingDisplay
              :message="processingMessage"
              :sub-message="processingSubMessage"
              :progress="progress"
              :show-progress="true"
            />
            </div>
            
            <el-alert
              v-if="loading && showQueueAlert"
              type="warning"
              :closable="false"
              class="mb-4"
              show-icon
            >
              <template #title>当前AI资源紧张，请耐心等待</template>
              <template v-if="queueAlertLines.length">
                <p v-for="line in queueAlertLines" :key="line">{{ line }}</p>
              </template>
              <template v-else>
                <p>任务排队中，系统会按顺序自动开始处理</p>
              </template>
            </el-alert>
            
            <div
              v-if="!loading && activeResultMeta"
              class="vector-result-card hover-lift flex-1"
            >
              <div class="flex flex-col gap-3 md:flex-row md:items-center md:justify-between mb-4 result-header">
                <div>
                  <h4 class="text-xl font-semibold">
                    {{ activeResultMeta.file_name || '重绘结果' }}
                  </h4>
                  <p class="text-sm text-gray-500 mt-1">
                    完成时间：{{ formatDisplayDate(activeResultMeta.completed_at) }}
                  </p>
                </div>
                <div class="flex items-center gap-2">
                <el-button
                  type="primary"
                  size="large"
                  :disabled="!activeResultMeta.download_url && !activeResultMeta.raw_path"
                  @click="downloadVectorFile(activeResultMeta)"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Document /></el-icon>
                    下载重绘结果
                  </span>
                </el-button>
                <el-button
                  v-if="selectedHistoryItem"
                  type="primary"
                  size="large"
                  @click="handlePublishToWorks"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Promotion /></el-icon>
                    发布到作品广场
                  </span>
                </el-button>
                  <el-button
                    v-if="selectedHistoryItem"
                    type="primary"
                    size="large"
                    @click="closePreview"
                  >
                    <span class="flex items-center gap-2">
                      <el-icon><Close /></el-icon>
                      关闭预览
                    </span>
                  </el-button>
                </div>
              </div>

              <div class="result-main">
                <!-- Before/After 对比组件 - 只有AI重绘才显示拉杆对比，需要同时有原图和重绘结果，且原图加载成功 -->
                <div
                  v-if="activePreviewUrl && originalImageUrl && originalImageLoaded && !originalImageError"
                  class="fill-area before-after-container"
                >
                  <BeforeAfter
                    :before-image="activePreviewUrl"
                    :after-image="originalImageUrl"
                    :initial-position="50"
                    :reverse="true"
                    :full-height="true"
                  />
                </div>
                
                <!-- 原图加载中 -->
                <div
                  v-else-if="activePreviewUrl && originalImageUrl && !originalImageLoaded && !originalImageError"
                  class="vector-preview fill-area"
                >
                  <div class="flex items-center justify-center p-8 loading-state">
                    <el-icon class="is-loading" :size="24"><Loading /></el-icon>
                    <span class="ml-2 text-gray-500">加载原图中...</span>
                  </div>
                  <!-- 使用 1x1 透明像素来预加载原图 -->
                  <img
                    :src="originalImageUrl"
                    alt="原图"
                    style="position: absolute; width: 1px; height: 1px; opacity: 0; pointer-events: none;"
                    @load="handleOriginalImageLoad"
                    @error="handleOriginalImageError"
                  />
                </div>
                
                <!-- 原图加载失败，只显示重绘结果 -->
                <div
                  v-else-if="activePreviewUrl && originalImageUrl && originalImageError"
                  class="vector-preview fill-area"
                >
                  <img
                    :src="activePreviewUrl"
                    alt="重绘结果"
                    class="vector-preview-image"
                    @error="(e) => { console.error('[图片加载失败]', activePreviewUrl, e); ElMessage.error('图片加载失败，请检查文件路径') }"
                    @load="() => {}"
                  />
                </div>
                
                <!-- 如果没有原图，只显示重绘结果 -->
                <div v-else-if="activePreviewUrl" class="vector-preview fill-area">
                  <img
                    :src="activePreviewUrl"
                    alt="重绘结果"
                    class="vector-preview-image"
                    @error="(e) => { console.error('[图片加载失败]', activePreviewUrl, e); ElMessage.error('图片加载失败，请检查文件路径') }"
                    @load="() => {}"
                  />
                </div>
                
                <el-alert
                  v-if="!activePreviewUrl"
                  type="info"
                  :closable="false"
                  class="result-alert"
                  title="当前格式暂不支持在线预览，请使用下载按钮下载文件查看。"
                />

              </div>
            </div>
        </div>
        
          <!-- 历史记录抽屉 - 在处理结果容器内 -->
          <el-drawer
            v-model="showHistoryDrawer"
            direction="rtl"
            size="320px"
            class="history-drawer-inner"
            :with-header="false"
            :modal="false"
            :append-to-body="false"
            :style="{ '--el-drawer-bg-color': 'transparent', background: 'transparent', backgroundColor: 'transparent' }"
          >
            <template #default>
              <div class="history-drawer-content">
            <AIHistoryPanel 
              :items="historyItems" 
              :loading="historyLoading" 
                  :show-close-button="true"
              @refresh="fetchHistory" 
              @view="viewHistoryItem"
              @delete="handleDeleteHistory"
                  @close="showHistoryDrawer = false"
            />
              </div>
            </template>
          </el-drawer>
        </div>
      </div>
    </div>

    <!-- 发布到作品广场对话框 -->
    <el-dialog
      v-model="showPublishDialog"
      title="发布到作品广场"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="publishFormRef"
        :model="publishForm"
        :rules="publishRules"
        label-width="80px"
      >
        <el-form-item label="作品图片">
          <div class="publish-image-preview">
            <img v-if="publishImageUrl" :src="publishImageUrl" alt="作品预览" class="preview-image" />
            <div v-else class="preview-placeholder">
              <el-icon :size="48"><Picture /></el-icon>
              <p>暂无图片</p>
            </div>
          </div>
        </el-form-item>
        
        <el-form-item label="作品标题" prop="title">
          <el-input
            v-model="publishForm.title"
            placeholder="请输入作品标题"
            maxlength="120"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="作品描述" prop="description">
          <el-input
            v-model="publishForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入作品描述（可选）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="作品分类" prop="category">
          <el-input
            v-model="publishForm.category"
            placeholder="请输入作品分类（可选）"
            maxlength="50"
          />
        </el-form-item>
        
        <el-form-item label="标签" prop="tags">
          <el-input
            v-model="publishForm.tagsInput"
            placeholder="请输入标签，多个标签用逗号分隔（可选）"
            @blur="handlePublishTagsBlur"
          />
        </el-form-item>
        
        <el-form-item label="价格" prop="price">
          <el-input-number
            v-model="publishForm.price"
            :min="0"
            :max="10000"
            :precision="0"
            placeholder="0表示免费"
          />
          <span style="margin-left: 10px; color: #909399;">积分（0表示免费）</span>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showPublishDialog = false">取消</el-button>
        <el-button type="primary" @click="handlePublishSubmit" :loading="publishing">
          发布
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onActivated, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Picture, MagicStick, Document, Loading, CaretTop, QuestionFilled, Close, Promotion } from '@element-plus/icons-vue'
import api from '../../api'
import { useUserStore } from '../../stores/user'
import AIHistoryPanel from '../../components/ai/AIHistoryPanel.vue'
import ImageUploadBox from '../../components/ai/ImageUploadBox.vue'
import AIFeatureHeader from '../../components/ai/AIFeatureHeader.vue'
import ProcessingLogs from '../../components/ai/ProcessingLogs.vue'
import ProcessingDisplay from '../../components/ai/ProcessingDisplay.vue'
import BeforeAfter from '../../components/ai/BeforeAfter.vue'
import { emitScoreChanged } from '../../utils/scoreSync'
import { pollTaskStatus, TaskStatus } from '../../utils/taskPolling'
import { getOriginalImageUrl } from '../../utils/imageUrl'

const DEFAULT_POSITIVE_PROMPT =
  'Cinematic, High Contrast, highly detailed, taken using a Canon EOS R camera, hyper detailed photo - realistic maximum detail, 32k, Color Grading, ultra HD, extreme meticulous detailing, skin pore detailing, hyper sharpness, perfect without deformations.'
const DEFAULT_NEGATIVE_PROMPT =
  'painting, oil painting, illustration, drawing, art, sketch, oil painting, cartoon, CG Style, 3D render, unreal engine, blurring, dirty, messy, worst quality, low quality, frames, watermark, signature, jpeg artifacts, deformed, lowres, over-smooth'

const stylePresets = [
  {
    label: '通用风格',
    value: 'general',
    positivePrompt:
      'Vector graphics,watercolor flowers,Cinematic,High Contrast,highly detailed,taken using a Canon EOS R camera,hyper detailed photo - realistic maximum detail,64k,ColorGrading,ultra HD,extreme meticulous detailing,skin pore detailing,hyper sharpness,perfect without deformations.',
    negativePrompt:
      'Noise points,Stripes,cloth,Depth of Field,painting,oil painting,illustration,drawing,art,sketch,oil painting,cartoon,CG Style,3D render,unreal engine,blurring,dirty,messy,worst quality,low quality,frames,watermark,signature,jpeg artifacts,deformed,low-res,over-smooth.',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is a realistic photography, not an art painting.'
  },
  {
    label: '矢量风格',
    value: 'vector',
    positivePrompt:
      'Hard-edge color blocks, vector graphics, clear lines, watercolor flowers, movies, high contrast, high detail, shot with Canon EOS R camera, ultra-detail photos - realistic maximum detail, 64k, color grading, ultra-high definition, extremely fine details, detail processing, ultra-clarity, perfect without distortion.',
    negativePrompt:
      'Noise points,Stripes,cloth,Depth of Field,painting,oil painting,illustration,drawing,art,sketch,oil painting,cartoon,CG Style,3D render,unreal engine,blurring,dirty,messy,worst quality,low quality,frames,watermark,signature,jpeg artifacts,deformed,low-res,over-smooth.',
    llavaPrompt:
      'Describe this image and its style in a very detailed way. This is a work of vector graphics, not an artistic painting.'
  },
  {
    label: '真实风格',
    value: 'realistic',
    positivePrompt:
      'Cinematic,High Contrast,highly detailed,taken using a Canon EOS R camera,hyper detailed photo - realistic maximum detail,64k,ColorGrading,ultra HD,extreme meticulous detailing,skin pore detailing,hyper sharpness,perfect without deformations.',
    negativePrompt:
      'Depth of Field,painting,oil painting,illustration,drawing,art,sketch,oil painting,cartoon,CG Style,3D render,unreal engine,blurring,dirty,messy,worst quality,low quality,frames,watermark,signature,jpeg artifacts,deformed,low-res,over-smooth.',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is a realistic photography, not an art painting.'
  },
  {
    label: '花卉风格',
    value: 'floral',
    positivePrompt: '64K HD hand-painted roses',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. These are HD hand-painted roses, not art.'
  },
  {
    label: '手绘风格',
    value: 'handdrawn',
    positivePrompt: '64K HD hand-painted flowers',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. These are HD Hand-painted flower, not art.'
  },
  {
    label: '插图插画',
    value: 'illustration',
    positivePrompt:
      '64K HD illustration,smudging,watercolor flowers,Cinematic,High Contrast,highly detailed,taken using a Canon EOS R camera,hyper detailed photo - realistic maximum detail,64k,ColorGrading,ultra HD,extreme meticulous detailing,skin pore detailing,hyper sharpness,perfect without deformations.',
    negativePrompt:
      'Noise points,Depth of Field,painting, oil painting, illustration, drawing, art, sketch, oil painting, cartoon, CG Style, 3D render, unreal engine, blurring, dirty, messy, worst quality, low quality, frames, watermark, signature, jpeg artifacts, deformed, low-res, over-smooth',
    llavaPrompt:
      'Describe the image and its style in a very detailed way. This is high-definition illustration, not art.'
  },
  {
    label: '抽象艺术',
    value: 'abstract',
    positivePrompt:
      'Vibrant,expressive brushwork,dynamic color schemes,dream-like elements,intricate detailing,high artistic value,creative composition,imaginative,aesthetically pleasing,gallery quality,enhanced texture and depth,enriched visual storytelling,artistic flair.',
    negativePrompt:
      'Noise points,hyper-realistic,photo-realistic,clinical,sterile,mundane,bland,straightforward,pixelated,low-resolution,default settings,poor composition,lack of creativity,unimaginative,plain,generic,uninspired,dull,simplistic,minimal detailing',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is an artistic image like a painting.'
  },
  {
    label: '人物风格',
    value: 'portrait',
    positivePrompt:
      'Natural,detailed,balanced enhancement,preserving authentic skin textures,natural lighting and shadow fidelity,faithful color representation,subtle detailing in hair and eye intricacies,realistic body proportions,clear facial features without distortion,refined but not overdone,maintaining true character and expression.',
    negativePrompt:
      'Noise points,over-processed,artificial,exaggerated features,unnatural skin smoothing,unrealistic proportions,distorted anatomy,loss of facial expression,overly sharp or blurred details,caricature-like,cartoonish,synthetic,loss of original essence,oversaturated colors,shadow and highlight loss.',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is a realistic image of a person.'
  },
  {
    label: '山水画风格',
    value: 'landscape',
    positivePrompt:
      'Vivid,expansive detailing,enhanced natural textures,rich color depth,dynamic range optimization,realistic lighting and atmospheric effects,clear horizon lines,intricate detailing in flora and fauna,immersive depth of field, panoramic integrity preserved,true-to-life scale and perspective.',
    negativePrompt:
      'Noise points,oversaturated,unnatural color balance,loss of detail in shadows or highlights,flattened perspective,artificial enhancements,distorted dimensions,unrealistic textures,overly sharp or blurred elements,cartoonish appearance,loss of natural ambiance,disrupted natural harmony',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is of a landscape or outdoor scenery.'
  },
  {
    label: '动画风格',
    value: 'anime',
    positivePrompt:
      'Crisp,vibrant colors,clean lines,anime,enhanced texture and depth in hair and clothing,subtle shading and lighting to maintain 3D aesthetic,clear facial expressions and eye details,consistent character proportions,smooth motion lines,balanced color gradients,preserving the unique essence of anime artistry.',
    negativePrompt:
      'Noise points,over-smoothed textures,loss of line art detail,distorted character features,inconsistent shading or lighting,overly realistic textures,broken proportions,loss of original color scheme,diminished expressiveness,blurred motion effects,realistic, photograph',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is of a scene or character from an anime style media.'
  },
  {
    label: '卡通动漫',
    value: 'cartoon',
    positivePrompt:
      'Bright,saturated colors,smooth and clear lines,enhanced textural details in backgrounds and characters,appropriate shading and lighting to emphasize depth without compromising the animated look,distinct facial expressions,consistent character proportions,fluid motion portrayal,rich color palettes,retaining the lively and dynamic essence of animation.',
    negativePrompt:
      'Noise points,over-smoothed textures that erase line art,distorted character anatomy,mismatched shading or lighting that flattens depth,overly detailed textures that clash with animation\'s stylized nature,inconsistent color schemes,reduced clarity in facial expressions,unnatural motion blur,deviation from the animated aesthetic',
    llavaPrompt:
      'Describe this image and its style in a very detailed manner. The image is of an animated character or scene.'
  },
  {
    label: '水彩风格',
    value: 'watercolor',
    positivePrompt: '64K HD watercolor effect',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is watercolor HD, not oil painting.'
  },
  {
    label: '3D 立体风格',
    value: 'threeD',
    positivePrompt: '64K HD 3D three-dimensional flower texture',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt:
      'Describe the image and its style in a very detailed way. This is a 3D three-dimensional flower texture high-definition painting, not an art oil painting.'
  },
  {
    label: '绣花刺绣',
    value: 'embroidery',
    positivePrompt: '64K HD,embroidery',
    negativePrompt: 'Depth of Field,Solid background,Solid base color,fuzzy, hazy',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is an embroidery HD, not an art painting.'
  },
  {
    label: '牛仔纹路',
    value: 'denim',
    positivePrompt:
      '64K HD denim print,Vector graphics,watercolor flowers,Cinematic,High Contrast,highly detailed,taken using a Canon EOS R camera,hyper detailed photo - realistic maximum detail,64k,Color Grading,ultra HD,extreme meticulous detailing,skin pore detailing,hyper sharpness,perfect without deformations.',
    negativePrompt:
      'Noise points,hazy,fuzzy,The background color is mixed,Stripes,cloth,Depth of Field,painting,oil painting,illustration,drawing,art,sketch,oil painting,cartoon,CG Style,3D render,unreal engine,blurring,dirty,messy,worst quality,low quality,frames,watermark,signature,jpeg artifacts,deformed,lowres,over-smooth.',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is a denim HD, not an art painting.'
  },
  {
    label: '皮带链条',
    value: 'beltChain',
    positivePrompt: '64K HD belt chain',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is a HD of a belt and chain, not an art painting.'
  },
  {
    label: '卡通人物',
    value: 'toonCharacter',
    positivePrompt: '64K HD cartoon characters',
    negativePrompt: 'Noise points,streak,Cloth pattern,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. These are high-definition cartoon characters, not art paintings.'
  },
  {
    label: '油画风格',
    value: 'oilPainting',
    positivePrompt: '64K HD oil painting',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is high-definition oil painting, not art painting.'
  },
  {
    label: '豹纹风格',
    value: 'leopard',
    positivePrompt: '64K HD leopard print',
    negativePrompt: 'Noise points,Depth of Field,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is leopard print in HD, not art.'
  },
  {
    label: '晕染风格',
    value: 'smudge',
    positivePrompt: '64K HD tie-dye,smudging',
    negativePrompt: 'Noise points,hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is HD tie-dye, not art.'
  },
  {
    label: '扎染风格',
    value: 'tieDye',
    positivePrompt:
      '64K HD tie-dye,smudging,Cinematic,High Contrast,highly detailed,taken using a Canon EOS R camera,hyper detailed photo - realistic maximum detail,64k,ColorGrading,ultra HD,extreme meticulous detailing,skin pore detailing,hyper sharpness,perfect without deformations.',
    negativePrompt:
      'Noise points,Depth of Field,painting,oil painting,illustration,drawing,art,sketch,oil painting,cartoon,CG Style, 3D render,unreal engine,blurring,dirty,messy,worst quality,low quality,frames,watermark,signature,jpeg artifacts,deformed,low-res,over-smooth.',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is HD tie-dye, not art.'
  },
  {
    label: '色织针织',
    value: 'yarnDyed',
    positivePrompt: '64K HD Yarn-dyed',
    negativePrompt: 'hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is a high definition yarn-dyed, not art painting.'
  },
  {
    label: '毛衣风格',
    value: 'sweater',
    positivePrompt: '64K HD sweater',
    negativePrompt: 'hazy,fuzzy,The background color is mixed',
    llavaPrompt: 'Describe the image and its style in a very detailed way. This is an HD sweater, not an art painting.'
  }
]

const styleOptions = stylePresets.map(({ label, value }) => ({ label, value }))

const modelOptions = [
  { label: '1. 高清重绘模型还原度增强版_v3.0.safetensors', value: 'ultra_v0q' },
  { label: '2. 相似度重绘模型_v4.0.safetensors', value: 'ultra_v0f' }
]

const outputModeOptions = [
  { label: '标准单图', value: 'single' },
  { label: '对比滑块', value: 'slider' },
  { label: '多张采样', value: 'multi' }
]

const samplerOptions = [
  { label: 'DPM++ 2M', value: 'dpmpp_2m' },
  { label: 'DPM++ SDE Karras', value: 'dpmpp_sde_karras' },
  { label: 'Euler a', value: 'euler_a' }
]

const paramPresetOptions = [
  { label: '通用画质（Quality）', value: 'quality' },
  { label: '高还原（Fidelity）', value: 'fidelity' }
]

const panelOptions = [
  { label: '基础配置', value: 'basic' },
  { label: '尺寸与力度', value: 'dimensions' },
  { label: '采样与模型', value: 'sampling' },
  { label: '输出与类型', value: 'output' },
  { label: '高级选项', value: 'advanced' },
  { label: '提示词配置', value: 'prompt' }
]

const diffDtypeOptions = [
  { label: 'fp32', value: 'fp32' },
  { label: 'fp16', value: 'fp16' },
  { label: 'bf16', value: 'bf16' }
]

const aeDtypeOptions = [
  { label: 'fp32', value: 'fp32' },
  { label: 'bf16', value: 'bf16' }
]

const colorFixOptions = [
  { label: 'None', value: 'None' },
  { label: 'AdaIn', value: 'AdaIn' },
  { label: 'Wavelet', value: 'Wavelet' }
]

const modelSelectOptions = [
  { label: 'v0-Q', value: 'v0-Q' },
  { label: 'v0-F', value: 'v0-F' }
]

const paramHelpTexts = {
  upscale: '决定输出图像放大的倍数，提升尺寸同时保持细节。',
  steps: 'Ultra 迭代次数，步数越高细节越丰富但耗时更长。',
  sCfg: '控制文字提示对生成结果的影响力度。',
  sStage1: '第一阶段的结构还原力度，适合控制大形态。',
  sStage2: '第二阶段的细节引导力度，微调纹理与光影。',
  sampler: '选择 Ultra 使用的扩散取样算法，不同算法风格略有差异。',
  paramPreset: 'Quality/Fidelity 预设用于快速切换常用的参数组合。',
  modelSelect: '在不同 Ultra 模型之间切换，兼顾画质与光感。',
  sChurn: '为采样过程引入扰动，适度提高随机性防止死板。',
  sNoise: '控制初始噪点强度，影响还原度与创意度。',
  outputMode: '决定输出形式：单图、对比或多张采样。',
  diffDtype: '推理时扩散过程的数据精度，兼顾速度与质量。',
  aeDtype: '自动编码器部分的数据精度，会影响解码细节。',
  colorFix: '在输出阶段进行颜色还原或风格化处理的方式。',
  linearCfg: '启用后 CFG 会线性渐变，前期更自由、后期更稳定。',
  linearStage2: '让阶段2引导值渐变，柔和过渡细节增强力度。',
  cfgStart: '线性 CFG 的起始强度，决定前期引导程度。',
  stage2Start: '阶段2 引导的初始值，影响第二阶段的介入点。',
  seed: '固定种子可以复现相同结果，随机则每次输出不同。'
}

const getHelpText = (key) => paramHelpTexts[key] || '调整此参数以获得更好的重绘效果。'

const sChurnOptions = [
  { label: '0', value: 0 },
  { label: '5', value: 5 },
  { label: '10', value: 10 },
  { label: '20', value: 20 },
  { label: '30', value: 30 },
  { label: '40', value: 40 }
]

const sNoiseOptions = [
  { label: '1.000', value: 1.000 },
  { label: '1.003', value: 1.003 },
  { label: '1.005', value: 1.005 },
  { label: '1.010', value: 1.010 },
  { label: '1.050', value: 1.050 },
  { label: '1.100', value: 1.100 }
]

const paramPresetMap = {
  quality: {
    sCfg: 4,
    cfgStart: 3,
    sNoise: 1.00
  },
  fidelity: {
    sCfg: 4,
    cfgStart: 1,
    sNoise: 1.01
  }
}

const createDefaultForm = () => ({
  jobNote: '',
  enablePromptEnhancer: false,
  enableImagePrompt: true,
  stylePreset: styleOptions[0].value,
  modelVariant: modelOptions[0].value,
  outputMode: outputModeOptions[0].value,
  prompt: '',
  imageHint: '',
  positivePrompt: '',
  negativePrompt: '',
  useRandomSeed: false,
  seed: null,
  upscale: 1,
  steps: 45,
  sCfg: 4,
  sStage1: -1,
  sStage2: 1,
  sampler: samplerOptions[0].value,
  paramPreset: 'quality',
  sChurn: 5,
  sNoise: 1.003,
  linearCfg: true,
  cfgStart: 3,
  linearStage2: false,
  stage2Start: 0,
  diffDtype: 'fp16',
  aeDtype: 'bf16',
  colorFix: 'Wavelet',
  modelSelect: 'v0-F',
  gamma: 1.0,
  numSamples: 1,
  temperature: 0.2,
  topP: 0.7,
  llavaQuestion:
    'Describe this image and its style in a very detailed manner. The image is a realistic photography, not an art painting.'
})

const file = ref(null)
const loading = ref(false)
const result = ref(null)
const logs = ref([])
const activePanel = ref(panelOptions[0].value)
const historyLoading = ref(false)
const historyItems = ref([])
const progress = ref(0)
const cancelPolling = ref(null)
const selectedHistoryItem = ref(null)
const showHistoryDrawer = ref(false)
const currentTaskId = ref(null)
const queueInfo = reactive({
  inQueue: false,
  position: 0,
  queueLength: 0,
  activeSlots: 0,
  maxSlots: 1
})
const TASK_STORAGE_KEY = 'ai_redraw_task'
const VIEW_STATE_STORAGE_KEY = 'ai_redraw_state'
const PAGE_LOADED_KEY = 'ai_redraw_page_loaded'
// 提交硬上限：10 百万像素（与后端校验保持一致）
const MAX_SUBMIT_PIXELS = 10 * 1e6
// 自动调整的安全上限：9 百万像素，超过则自动记录并收缩高精尺度
const MAX_EFFECTIVE_PIXELS = 9 * 1e6

// 分辨率信息
const imageResolution = reactive({
  originalWidth: 0,
  originalHeight: 0,
  outputWidth: 0,
  outputHeight: 0
})

// 实际生效的高精尺度（可能因为像素上限被自动收缩）
const effectiveUpscale = ref(1)

// 生成随机种子
const generateRandomSeed = () => {
  return Math.floor(Math.random() * 2147483647) + 1
}

const form = reactive(createDefaultForm())
const randomSeedPreview = ref(generateRandomSeed())

// 保存配置到localStorage
const saveConfig = () => {
  const config = {
    form: { ...form },
    activePanel: activePanel.value,
    randomSeedPreview: randomSeedPreview.value
  }
  localStorage.setItem('ai_redraw_config', JSON.stringify(config))
}

// 恢复配置从localStorage
const restoreConfig = () => {
  const savedConfig = localStorage.getItem('ai_redraw_config')
  if (savedConfig) {
    try {
      const config = JSON.parse(savedConfig)
      if (config.form) {
        Object.assign(form, config.form)
      }
      if (config.activePanel) {
        activePanel.value = config.activePanel
      }
      if (config.randomSeedPreview) {
        randomSeedPreview.value = config.randomSeedPreview
      }
    } catch (error) {
      console.error('恢复配置失败:', error)
    }
  }
}

// 监听表单变化，自动保存
watch(() => form, () => {
  saveConfig()
}, { deep: true })

watch(activePanel, () => {
  saveConfig()
})

const getStylePreset = (value) => stylePresets.find((preset) => preset.value === value)

const applyStylePresetPrompts = (presetValue) => {
  const preset = getStylePreset(presetValue)
  if (!preset) return
  form.positivePrompt = preset.positivePrompt
  form.negativePrompt = preset.negativePrompt
  form.llavaQuestion = preset.llavaPrompt
}

// 初始化时，如果使用随机种子，生成一个随机种子值
if (form.useRandomSeed && !form.seed) {
  randomSeedPreview.value = generateRandomSeed()
}

const applyParamPreset = (presetKey, options = { silent: false }) => {
  const preset = paramPresetMap[presetKey]
  if (!preset) return
  form.sCfg = preset.sCfg
  form.cfgStart = preset.cfgStart
  form.sNoise = preset.sNoise
  if (!options.silent) {
    const label = paramPresetOptions.find((item) => item.value === presetKey)?.label
    if (label) {
      ElMessage.success(`已应用 ${label} 预设`)
    }
  }
}

applyParamPreset(form.paramPreset, { silent: true })

const handlePresetChange = (value) => {
  form.paramPreset = value
  applyParamPreset(value)
}

const handlePresetReset = () => {
  Object.assign(form, createDefaultForm())
  // 重置后，如果使用随机种子，生成一个随机种子值
  if (form.useRandomSeed) {
    form.seed = null
    randomSeedPreview.value = generateRandomSeed()
  }
  applyParamPreset(form.paramPreset, { silent: true })
  applyStylePresetPrompts(form.stylePreset)
  ElMessage.success('已恢复默认参数')
}

const handleRandomSeed = () => {
  const newSeed = generateRandomSeed()
  if (form.useRandomSeed) {
    randomSeedPreview.value = newSeed
  } else {
    form.seed = newSeed
  }
}

const seedDisplay = computed(() => {
  const value = form.useRandomSeed
    ? randomSeedPreview.value
    : form.seed ?? randomSeedPreview.value
  return String(value ?? '随机')
})

watch(
  () => form.useRandomSeed,
  (val) => {
    if (val) {
      // 选中随机种子时，自动生成一个随机种子值用于展示
      form.seed = null
      randomSeedPreview.value = generateRandomSeed()
    }
  }
)

watch(
  () => form.stylePreset,
  (value) => {
    applyStylePresetPrompts(value)
  },
  { immediate: true }
)

const userStore = useUserStore()
const router = useRouter()

const stripTrailingSlash = (value = '') => value.replace(/\/+$/, '')

const getBrowserProtocol = () => (typeof window !== 'undefined' ? window.location.protocol : 'https:')

const getFileBaseUrl = () => {
  const envFileBase = stripTrailingSlash(import.meta.env.VITE_FILE_BASE_URL || '')
  if (envFileBase) return envFileBase

  const envApiBase = stripTrailingSlash(import.meta.env.VITE_API_BASE_URL || '')
  if (envApiBase) {
    const withoutApi = stripTrailingSlash(envApiBase.replace(/\/api$/i, ''))
    return withoutApi || envApiBase
  }

  if (typeof window !== 'undefined') {
    return window.location.origin
  }

  return ''
}

const fileBaseUrl = getFileBaseUrl()

const getDefaultBaseUrl = () => {
  if (typeof window !== 'undefined') {
    return window.location.origin
  }
  return ''
}

const normalizePath = (path) => {
  if (!path) return ''
  const normalized = path.replace(/\\/g, '/')
  
  // 检测 Windows 绝对路径（如 C:/、G:/、D:/ 等）
  const windowsAbsolutePathMatch = normalized.match(/^([A-Za-z]:)(\/.*)?$/i)
  if (windowsAbsolutePathMatch) {
    // Windows 绝对路径，保持原样（不添加前导斜杠）
    // 这些路径需要通过 API 访问，而不是直接作为 URL
    return normalized
  }
  
  if (normalized.startsWith('http://') || normalized.startsWith('https://')) {
    return normalized
  }
  if (normalized.startsWith('//')) {
    return `${getBrowserProtocol()}${normalized}`
  }
  if (normalized.startsWith('/')) {
    return normalized
  }
  return `/${normalized.replace(/^\/+/, '')}`
}

const resolveDownloadUrl = (url) => {
  if (!url) return ''
  const baseUrl = fileBaseUrl || getDefaultBaseUrl()
  
  // 如果已经是完整的 URL，直接返回（不要再次编码）
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  
  // 如果是 API 路径（以 /api/ 开头），直接使用，不要再次编码
  // 因为后端可能已经返回了正确编码的路径
  if (url.startsWith('/api/')) {
    return baseUrl ? `${baseUrl}${url}` : url
  }
  
  if (url.startsWith('//')) {
    return `${getBrowserProtocol()}${url}`
  }
  
  // 检测 Windows 绝对路径（如 C:/、G:/、D:/ 等）
  const windowsAbsolutePathMatch = url.match(/^([A-Za-z]:)(\/.*)?$/i)
  if (windowsAbsolutePathMatch) {
    // Windows 绝对路径需要通过 API 访问
    // 尝试从路径中提取相对路径部分，构建 API URL
    // 例如：G:/项目/子非鱼/zifeiyu/AI/z0/diaomao2/file.png
    // 需要转换为 /api/ai/files/repaint/diaomao2/file.png
    
    // 如果路径包含常见的文件存储目录，尝试提取相对路径
    const pathParts = url.split('/')
    // 查找可能的文件类型标识（如 z0, z2, z3 等）
    const fileTypeIndicators = ['z0', 'z2', 'z3', 'z7', 'z9', 'out_SwiftAI', 'uploads_repaint', 'uploads_extract', 'uploads_premium', 'uploads_enhanced', 'uploads_seamless', 'uploads_vectorize']
    
    for (let i = 0; i < pathParts.length; i++) {
      const part = pathParts[i]
      if (fileTypeIndicators.includes(part)) {
        // 找到文件类型标识，提取后续路径
        const relativePath = pathParts.slice(i + 1).join('/')
        if (relativePath) {
          // 映射文件类型标识到 API 路径
          const typeMap = {
            'z0': 'repaint',
            'z2': 'vectorize',
            'z3': 'extract',
            'z7': 'enhanced',
            'z9': 'seamless',
            'out_SwiftAI': 'premium',
            'uploads_repaint': 'uploads_repaint',
            'uploads_extract': 'uploads_extract',
            'uploads_premium': 'uploads_premium',
            'uploads_enhanced': 'uploads_enhanced',
            'uploads_seamless': 'uploads_seamless',
            'uploads_vectorize': 'uploads_vectorize'
          }
          const apiType = typeMap[part] || part
          // 检查路径是否已经编码过（包含 %）
          // 如果已经编码过，直接使用；否则才进行编码
          const isEncoded = /%[0-9A-F]{2}/i.test(relativePath)
          let finalPath = relativePath
          if (!isEncoded) {
            // 只对未编码的路径进行编码，且只编码路径中的文件名部分，保留目录分隔符
            finalPath = relativePath.split('/').map(segment => {
              // 如果段已经包含编码字符，就不再次编码
              if (/%[0-9A-F]{2}/i.test(segment)) {
                return segment
              }
              return encodeURIComponent(segment)
            }).join('/')
          }
          return baseUrl ? `${baseUrl}/api/ai/files/${apiType}/${finalPath}` : `/api/ai/files/${apiType}/${finalPath}`
        }
      }
    }
    
    // 如果无法识别，返回空字符串，让调用方处理
    return ''
  }
  
  if (url.startsWith('/')) {
    // 如果是 /api/ 路径，确保返回完整URL
    if (url.startsWith('/api/')) {
      return baseUrl ? `${baseUrl}${url}` : `${window.location.origin}${url}`
    }
    return baseUrl ? `${baseUrl}${url}` : `${window.location.origin}${url}`
  }
  if (!baseUrl) {
    // 如果没有 baseUrl，尝试使用当前页面的 origin
    return url.startsWith('http://') || url.startsWith('https://') ? url : `${window.location.origin}/${url}`
  }
  return `${baseUrl}/${url}`
}

const extractFileName = (path) => {
  if (!path) return ''
  const segments = path.split(/[/\\]/)
  return segments[segments.length - 1] || ''
}

const decodeFileName = (value = '') => {
  if (!value) return ''
  try {
    return decodeURIComponent(value)
  } catch (err) {
    return value
  }
}

const extractExtension = (path) => {
  if (!path) return ''
  const match = path.split('.').pop()
  return match ? match.toLowerCase() : ''
}

const buildRepaintMeta = (rawPath, extra = {}) => {
  if (!rawPath) {
    return {
      output_path: '',
      download_url: '',
      raw_path: '',
      url: '',
      file_name: extra.file_name || '重绘结果',
      original_file_name: '',
      format: extra.format || 'png',
      completed_at: extra.completed_at || new Date(),
      fromHistory: extra.fromHistory || false
    }
  }
  
  // 如果 rawPath 已经是完整的 URL，直接使用
  const isFullUrl = rawPath && (rawPath.startsWith('http://') || rawPath.startsWith('https://'))
  const isApiPath = rawPath && rawPath.startsWith('/api/')
  
  // 标准化路径
  const normalizedPath = normalizePath(rawPath)
  
  // 构建下载 URL
  let downloadUrl = ''
  if (isFullUrl) {
    // 已经是完整 URL，直接使用
    downloadUrl = rawPath
  } else if (isApiPath) {
    // 已经是 API 路径，添加 baseUrl
    const baseUrl = fileBaseUrl || getDefaultBaseUrl()
    // 如果 baseUrl 为空，使用当前页面的 origin
    if (baseUrl) {
      downloadUrl = `${baseUrl}${rawPath}`
    } else {
      downloadUrl = `${window.location.origin}${rawPath}`
    }
  } else {
    // 需要解析为完整 URL
    downloadUrl = resolveDownloadUrl(normalizedPath || rawPath)
    
    // 如果 resolveDownloadUrl 返回空字符串（无法处理的绝对路径），
    // 尝试使用原始路径（可能是后端已经转换过的 URL）
    if (!downloadUrl && normalizedPath) {
      // 检查是否是 Windows 绝对路径
      const windowsAbsolutePathMatch = normalizedPath.match(/^([A-Za-z]:)(\/.*)?$/i)
      if (windowsAbsolutePathMatch) {
        // Windows 绝对路径，尝试从路径中提取信息构建 API URL
        // 这应该由后端处理，但如果后端没有处理，前端尝试处理
        downloadUrl = resolveDownloadUrl(normalizedPath)
        // 如果还是空，使用原始路径（可能会失败，但至少不会报错）
        if (!downloadUrl) {
          downloadUrl = normalizedPath
        }
      } else {
        // 其他情况，使用标准化路径
        const baseUrl = fileBaseUrl || getDefaultBaseUrl() || window.location.origin
        downloadUrl = `${baseUrl}${normalizedPath.startsWith('/') ? '' : '/'}${normalizedPath}`
      }
    }
    
    // 如果还是没有 downloadUrl，使用原始路径
    if (!downloadUrl) {
      downloadUrl = rawPath
    }
  }
  
  // 提取文件名（从 URL 路径中提取）
  let originalFileName = extra.file_name || ''
  if (!originalFileName && rawPath) {
    // 从路径中提取文件名，处理 URL 编码的情况
    const pathParts = rawPath.split('/')
    const lastPart = pathParts[pathParts.length - 1] || ''
    originalFileName = lastPart.split('?')[0] // 移除查询参数
  }
  
  const decodedFileName = decodeFileName(originalFileName)
  
  // 优先使用 extra.format，然后从文件名提取，最后使用默认值 'png'
  let format = extra.format
  if (!format && decodedFileName) {
    format = extractExtension(decodedFileName)
  }
  if (!format && originalFileName) {
    format = extractExtension(originalFileName)
  }
  if (!format && rawPath) {
    format = extractExtension(rawPath)
  }
  format = (format || 'png').toLowerCase()

  return {
    output_path: downloadUrl,
    download_url: downloadUrl,
    raw_path: normalizedPath || rawPath,
    url: normalizedPath || rawPath, // 使用标准化路径，让 activePreviewUrl 处理
    file_name: decodedFileName || originalFileName || '重绘结果',
    original_file_name: originalFileName,
    format,
    completed_at: extra.completed_at || new Date(),
    fromHistory: !!extra.fromHistory
  }
}

const activeResultMeta = computed(() => {
  if (result.value) {
    return result.value
  }
  if (selectedHistoryItem.value) {
    return selectedHistoryItem.value
  }
  return null
})

const previewableFormats = ['svg', 'png', 'jpg', 'jpeg', 'webp', 'bmp']

const activePreviewUrl = computed(() => {
  const meta = activeResultMeta.value
  if (!meta) {
    return ''
  }
  
  // 优先使用 download_url（如果已经是完整URL），然后是 raw_path，最后是 url
  let path = meta.download_url || meta.raw_path || meta.url || ''
  if (!path) {
    return ''
  }
  
  // 如果已经是完整的URL（http/https），直接返回
  if (path.startsWith('http://') || path.startsWith('https://')) {
    // 仍然需要检查格式
    const format = (meta.format || extractExtension(path) || '').toLowerCase()
    const knownUnsupportedFormats = ['pdf', 'zip', 'rar', 'txt', 'json', 'xml', 'html', 'css', 'js']
    if (format && knownUnsupportedFormats.includes(format)) {
      return ''
    }
    return path
  }
  
  // 检查格式（如果路径存在，尝试从路径推断格式）
  const format = (meta.format || extractExtension(path) || '').toLowerCase()
  
  // 只有当格式明确存在且不在支持列表中时，才拒绝显示
  // 如果格式为空或无法确定，允许尝试显示（让浏览器判断）
  const knownUnsupportedFormats = ['pdf', 'zip', 'rar', 'txt', 'json', 'xml', 'html', 'css', 'js']
  if (format && knownUnsupportedFormats.includes(format)) {
    return ''
  }
  
  // 否则进行路径标准化和URL解析
  const normalized = normalizePath(path)
  
  // 对于以 /api/ 开头的路径，确保添加 baseUrl
  let finalUrl = ''
  if (normalized.startsWith('/api/')) {
    const baseUrl = fileBaseUrl || getDefaultBaseUrl()
    // 如果 baseUrl 为空，使用当前页面的 origin
    if (baseUrl) {
      finalUrl = `${baseUrl}${normalized}`
    } else {
      // 如果没有 baseUrl，使用当前页面的 origin
      finalUrl = `${window.location.origin}${normalized}`
    }
  } else {
    finalUrl = resolveDownloadUrl(normalized) || normalized || path
    
    // 如果 resolveDownloadUrl 返回空或不是完整URL，尝试使用原始路径
    if (!finalUrl || (!finalUrl.startsWith('http://') && !finalUrl.startsWith('https://'))) {
      // 如果 normalized 是相对路径，尝试添加 baseUrl
      if (normalized && !normalized.startsWith('http://') && !normalized.startsWith('https://')) {
        const baseUrl = fileBaseUrl || getDefaultBaseUrl() || window.location.origin
        finalUrl = `${baseUrl}${normalized.startsWith('/') ? '' : '/'}${normalized}`
      } else {
        // 使用原始路径
        finalUrl = path
      }
    }
  }
  
  // 确保返回的URL不为空
  if (!finalUrl) {
    return ''
  }
  
  return finalUrl
})

// 保存任务的原图路径
const originalImagePath = ref('')
// 跟踪原图是否加载成功
const originalImageLoaded = ref(false)
const originalImageError = ref(false)

const originalImageUrl = computed(() => {
  // 优先使用任务保存的原图路径（用于恢复任务状态时显示原图）
  if (originalImagePath.value) {
    const imagePath = originalImagePath.value
    
    // 如果已经是完整的URL（http/https），直接返回
    if (imagePath.startsWith('http://') || imagePath.startsWith('https://')) {
      return imagePath
    }
    // 如果是 API 路径（以 /api/ 开头），检查并修复双重编码
    if (imagePath.startsWith('/api/')) {
      // 检查并修复双重编码
      let finalPath = imagePath
      if (imagePath.includes('%25')) {
        let decoded = imagePath
        let decodeCount = 0
        while (decoded.includes('%25') && decodeCount < 5) {
          try {
            decoded = decodeURIComponent(decoded)
            decodeCount++
          } catch (e) {
            break
          }
        }
        if (decoded.startsWith('/api/')) {
          finalPath = decoded
        }
      }
      const baseUrl = fileBaseUrl || getDefaultBaseUrl() || window.location.origin
      const finalUrl = baseUrl ? `${baseUrl}${finalPath}` : `${window.location.origin}${finalPath}`
      return finalUrl
    }
    // 其他情况，使用 normalizePath 和 resolveDownloadUrl 处理
    const normalized = normalizePath(imagePath)
    const url = resolveDownloadUrl(normalized)
    // 确保返回的是有效的URL（以http://或https://开头）
    if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
      return url
    }
    // 如果resolveDownloadUrl返回空，尝试使用baseUrl构建
    if (normalized) {
      const baseUrl = fileBaseUrl || getDefaultBaseUrl() || window.location.origin
      const finalUrl = `${baseUrl}${normalized.startsWith('/') ? '' : '/'}${normalized}`
      return finalUrl
    }
  }
  
  // 如果查看历史记录，从历史记录项中获取原图路径
  // 这样可以确保点击历史记录时，显示的是历史记录对应的原图，而不是当前上传的文件
  if (selectedHistoryItem.value?.image_path) {
    const imagePath = selectedHistoryItem.value.image_path
    // 如果已经是完整的URL（http/https），直接返回
    if (imagePath.startsWith('http://') || imagePath.startsWith('https://')) {
      return imagePath
    }
    // 如果是 API 路径（以 /api/ 开头），检查并修复双重编码
    if (imagePath.startsWith('/api/')) {
      // 检查并修复双重编码
      let finalPath = imagePath
      if (imagePath.includes('%25')) {
        let decoded = imagePath
        let decodeCount = 0
        while (decoded.includes('%25') && decodeCount < 5) {
          try {
            decoded = decodeURIComponent(decoded)
            decodeCount++
          } catch (e) {
            break
          }
        }
        if (decoded.startsWith('/api/')) {
          finalPath = decoded
        }
      }
      const baseUrl = fileBaseUrl || getDefaultBaseUrl() || window.location.origin
      return baseUrl ? `${baseUrl}${finalPath}` : `${window.location.origin}${finalPath}`
    }
    // 其他情况，使用 normalizePath 和 resolveDownloadUrl 处理
    const normalized = normalizePath(imagePath)
    const url = resolveDownloadUrl(normalized)
    // 确保返回的是有效的URL（以http://或https://开头）
    if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
      return url
    }
  }
  
  // 最后使用当前上传的文件
  if (file.value) {
    if (file.value instanceof File) {
      return URL.createObjectURL(file.value)
    }
    if (typeof file.value === 'string') {
      // 验证字符串是否是有效的URL
      if (file.value.startsWith('http://') || file.value.startsWith('https://') || file.value.startsWith('blob:')) {
        return file.value
      }
      // 如果不是有效URL，尝试解析
      const normalized = normalizePath(file.value)
      const url = resolveDownloadUrl(normalized)
      if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
        return url
      }
    }
  }
  
  return ''
})

// 监听 originalImageUrl 变化，重置加载状态
// 简化逻辑：只要有有效URL，就认为原图可用，把是否加载成功交给图像组件自身处理
let originalImageLoadTimeout = null
watch(originalImageUrl, (newUrl) => {
  if (originalImageLoadTimeout) {
    clearTimeout(originalImageLoadTimeout)
    originalImageLoadTimeout = null
  }
  
  originalImageLoaded.value = false
  originalImageError.value = false
  
  if (!newUrl) {
    return
  }
  
  // 直接标记为已加载，让 BeforeAfter 组件按 URL 自行加载原图
    originalImageLoaded.value = true
})

// 处理原图加载成功
const handleOriginalImageLoad = () => {
  if (originalImageLoadTimeout) {
    clearTimeout(originalImageLoadTimeout)
    originalImageLoadTimeout = null
  }
  originalImageLoaded.value = true
}

// 处理原图加载失败
const handleOriginalImageError = (event) => {
  if (originalImageLoadTimeout) {
    clearTimeout(originalImageLoadTimeout)
    originalImageLoadTimeout = null
  }
  originalImageError.value = true
  console.error('[原图加载失败]', {
    originalImageUrl: originalImageUrl.value,
    originalImagePath: originalImagePath.value,
    file: file.value,
    event: event
  })
  ElMessage.warning('原图加载失败，将只显示重绘结果')
}

const resetQueueInfo = () => {
  queueInfo.inQueue = false
  queueInfo.position = 0
  queueInfo.queueLength = 0
  queueInfo.activeSlots = 0
  queueInfo.maxSlots = 1
}

const updateQueueInfo = (meta = {}) => {
  if (!meta) return
  const queueSize = meta.queue_size ?? meta.queueSize
  const queuePosition = meta.queue_position ?? meta.queuePosition
  const inQueue = meta.in_queue ?? meta.inQueue
  const activeSlots = meta.active_slots ?? meta.activeSlots
  const maxSlots = meta.max_slots ?? meta.maxSlots

  if (typeof maxSlots === 'number' && maxSlots > 0) {
    queueInfo.maxSlots = maxSlots
  }
  if (typeof activeSlots === 'number') {
    queueInfo.activeSlots = activeSlots
  }
  if (typeof queueSize === 'number') {
    queueInfo.queueLength = queueSize
  }
  if (typeof queuePosition === 'number') {
    queueInfo.position = queuePosition
  }
  if (typeof inQueue === 'boolean') {
    queueInfo.inQueue = inQueue
  } else if (typeof queuePosition === 'number') {
    queueInfo.inQueue = queuePosition > 0
  } else {
    queueInfo.inQueue = false
  }

  if (!queueInfo.inQueue && queueInfo.queueLength === 0) {
    queueInfo.position = 0
  }
}

const processingMessage = computed(() =>
  queueInfo.inQueue ? '排队中，请稍候...' : 'AI 正在重绘中...'
)

const processingSubMessage = computed(() => {
  if (queueInfo.inQueue) {
    const ahead = Math.max((queueInfo.position || 1) - 1, 0)
    return ahead > 0
      ? `前面还有 ${ahead} 个任务，系统会自动按顺序处理`
      : '即将开始处理，请保持页面开启'
  }
  return '重绘过程中通常需要 2-5分钟，请保持页面开启'
})

const showQueueAlert = computed(() => queueInfo.inQueue)

const queueAlertLines = computed(() => {
  if (!showQueueAlert.value) return []
  const lines = []
  if (queueInfo.queueLength > 0) {
    lines.push(`当前排队任务数：${queueInfo.queueLength}`)
  }
  if (queueInfo.inQueue) {
    lines.push(`您当前排在第 ${queueInfo.position || 1} 位`)
  }
  return lines
})

// 任务视图状态持久化（包括处理中）
const saveTaskStateToStorage = () => {
  try {
    // 如果只是查看历史记录（没有当前任务ID，且结果来自历史），则不需要持久化
    if (!currentTaskId.value && result.value && result.value.fromHistory) {
      return
    }
    const stateData = {
      taskId: currentTaskId.value,
      originalImagePath: originalImagePath.value,
      result: result.value,
      loading: loading.value,
      progress: progress.value,
      logs: logs.value ? [...logs.value] : [],
      timestamp: Date.now()
    }
    localStorage.setItem(VIEW_STATE_STORAGE_KEY, JSON.stringify(stateData))
  } catch (error) {
    console.error('[保存状态] Redraw失败:', error)
  }
}

const clearSavedTaskState = () => {
  localStorage.removeItem(VIEW_STATE_STORAGE_KEY)
}

let saveStateTimeout = null
watch([currentTaskId, originalImagePath, result, loading, progress, logs], () => {
  if (saveStateTimeout) {
    clearTimeout(saveStateTimeout)
  }
  saveStateTimeout = setTimeout(() => {
    saveTaskStateToStorage()
  }, 400)
}, { deep: true })

// 计算处理后的分辨率
const calculateOutputResolution = () => {
  if (imageResolution.originalWidth === 0 || imageResolution.originalHeight === 0) {
    imageResolution.outputWidth = 0
    imageResolution.outputHeight = 0
    effectiveUpscale.value = 1
    return
  }

  // 应用高精尺度倍数
  let width = imageResolution.originalWidth * form.upscale
  let height = imageResolution.originalHeight * form.upscale

  // 确保两个维度都至少是 1024 像素
  if (Math.min(width, height) < 1024) {
    const upscaleFactor = 1024 / Math.min(width, height)
    width *= upscaleFactor
    height *= upscaleFactor
  }

  // 当前理论像素
  const pixels = width * height
  // 初始实际倍数 = 处理后的宽度 / 原始宽度
  let usedUpscale = imageResolution.originalWidth > 0
    ? width / imageResolution.originalWidth
    : form.upscale

  // 限制总像素不超过有效上限（9 百万像素），超过则记录下当前能达到的最大倍数
  if (pixels > MAX_EFFECTIVE_PIXELS) {
    const scaleFactor = Math.sqrt(MAX_EFFECTIVE_PIXELS / pixels)
    width *= scaleFactor
    height *= scaleFactor
    usedUpscale *= scaleFactor
  }

  imageResolution.outputWidth = Math.round(width)
  imageResolution.outputHeight = Math.round(height)
  effectiveUpscale.value = usedUpscale
}

// 读取图片尺寸
const loadImageDimensions = (imageFile) => {
  return new Promise((resolve) => {
    if (!imageFile) {
      imageResolution.originalWidth = 0
      imageResolution.originalHeight = 0
      calculateOutputResolution()
      resolve()
      return
    }

    const img = new Image()
    
    if (imageFile instanceof File) {
      const url = URL.createObjectURL(imageFile)
      img.onload = () => {
        imageResolution.originalWidth = img.width
        imageResolution.originalHeight = img.height
        calculateOutputResolution()
        URL.revokeObjectURL(url)
        resolve()
      }
      img.onerror = () => {
        imageResolution.originalWidth = 0
        imageResolution.originalHeight = 0
        calculateOutputResolution()
        URL.revokeObjectURL(url)
        resolve()
      }
      img.src = url
    } else if (typeof imageFile === 'string') {
      // 如果是字符串路径，尝试转换为 URL
      if (imageFile.startsWith('http://') || imageFile.startsWith('https://') || imageFile.startsWith('blob:')) {
        img.onload = () => {
          imageResolution.originalWidth = img.width
          imageResolution.originalHeight = img.height
          calculateOutputResolution()
          resolve()
        }
        img.onerror = () => {
          imageResolution.originalWidth = 0
          imageResolution.originalHeight = 0
          calculateOutputResolution()
          resolve()
        }
        img.src = imageFile
      } else {
        // 如果是文件路径，需要转换为可访问的 URL
        const normalized = normalizePath(imageFile)
        const url = resolveDownloadUrl(normalized)
        if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
          img.onload = () => {
            imageResolution.originalWidth = img.width
            imageResolution.originalHeight = img.height
            calculateOutputResolution()
            resolve()
          }
          img.onerror = () => {
            imageResolution.originalWidth = 0
            imageResolution.originalHeight = 0
            calculateOutputResolution()
            resolve()
          }
          img.src = url
        } else {
          imageResolution.originalWidth = 0
          imageResolution.originalHeight = 0
          calculateOutputResolution()
          resolve()
        }
      }
    } else {
      imageResolution.originalWidth = 0
      imageResolution.originalHeight = 0
      calculateOutputResolution()
      resolve()
    }
  })
}

const handleFileChange = async (uploadFile) => {
  file.value = uploadFile
  await loadImageDimensions(uploadFile)
}

// 监听 upscale 变化，重新计算输出分辨率
watch(
  () => form.upscale,
  () => {
    calculateOutputResolution()
  }
)

const ensureAuthenticated = async () => {
  if (userStore.isAuthenticated) {
    return true
  }

  const target = router.currentRoute.value.fullPath
  ElMessage.warning('请先登录再使用AI功能')
  router.push(`/login?redirect=${encodeURIComponent(target)}`)
  return false
}

const handleSubmit = async () => {
  if (!file.value) {
    ElMessage.warning('请先上传图片')
    return
  }
  
  // 如果 file.value 是字符串（从恢复状态来的），尝试从该路径获取文件对象
  let fileToUpload = file.value
  let isFileFromUrl = false // 标记文件是否从 URL 获取
  if (typeof file.value === 'string') {
    try {
      // 使用 normalizePath 和 resolveDownloadUrl 构建完整的URL（与显示逻辑一致）
      const normalized = normalizePath(file.value)
      let fileUrl = resolveDownloadUrl(normalized)
      
      // 如果 resolveDownloadUrl 返回空或无效，尝试直接构建URL
      if (!fileUrl || (!fileUrl.startsWith('http://') && !fileUrl.startsWith('https://'))) {
        if (file.value.startsWith('http://') || file.value.startsWith('https://')) {
          fileUrl = file.value
        } else {
          const baseUrl = import.meta.env.VITE_API_BASE_URL || window.location.origin
          fileUrl = file.value.startsWith('/') ? `${baseUrl}${file.value}` : `${baseUrl}/${file.value}`
        }
      }
      
      // 如果是 blob 或 data URL，无法重新获取
      if (fileUrl.startsWith('blob:') || fileUrl.startsWith('data:')) {
        ElMessage.warning('无法从缓存路径获取文件，请重新上传图片')
        return
      }
      
      // 确保是完整的 HTTP/HTTPS URL
      if (!fileUrl.startsWith('http://') && !fileUrl.startsWith('https://')) {
        ElMessage.warning('无法从缓存路径获取文件，请重新上传图片')
        return
      }
      
      // 从URL获取文件（优先使用后端 API，避免携带 cookies 触发 431）
      let blob
      
      // 如果 URL 是后端 API 路径，使用 axios 并明确设置 withCredentials: false
      if (fileUrl.includes('/api/ai/files/')) {
        try {
          // 提取 API 路径（移除域名部分）
          const apiPath = fileUrl.replace(/^https?:\/\/[^\/]+/, '')
          const response = await api.get(apiPath, {
            responseType: 'blob',
            withCredentials: false // 明确不携带 cookies
          })
          blob = response.data
        } catch (axiosError) {
          // 处理不同的错误状态码
          if (axiosError.response?.status === 431) {
            throw new Error('HTTP 431: 请求头过大，可能是 cookies 过大导致。请清除浏览器 cookies 后重试，或重新上传图片')
          } else if (axiosError.response?.status === 404) {
            console.warn('文件不存在（404），原始路径:', file.value, '解析后的URL:', fileUrl)
            throw new Error('文件不存在（404），文件可能已被删除或路径不正确。请重新上传图片')
          } else if (axiosError.response?.status) {
            throw new Error(`获取文件失败（HTTP ${axiosError.response.status}），请重新上传图片`)
          }
          throw axiosError
        }
      } else {
        // 对于其他 URL，使用 fetch 并设置 credentials: 'omit'
        const fetchOptions = {
        method: 'GET',
          credentials: 'omit', // 不携带 cookies
          cache: 'no-store', // 不使用缓存
          mode: 'cors', // CORS 模式
          redirect: 'follow', // 跟随重定向
        headers: {
            'Accept': 'image/*',
        }
        }
        
        let response
        try {
          response = await fetch(fileUrl, fetchOptions)
        } catch (fetchError) {
          // 如果是网络错误，可能是 431 错误在浏览器层面被拦截
          if (fetchError.message && fetchError.message.includes('431')) {
            throw new Error('HTTP 431: 请求头过大。请清除浏览器 cookies 后重试，或重新上传图片')
          }
          throw fetchError
        }
      
      if (!response.ok) {
          // 处理不同的错误状态码
          if (response.status === 431) {
            throw new Error('HTTP 431: 请求头过大，可能是 cookies 过大导致。请清除浏览器 cookies 后重试，或重新上传图片')
          } else if (response.status === 404) {
            console.warn('文件不存在（404），原始路径:', file.value, '解析后的URL:', fileUrl)
            throw new Error('文件不存在（404），文件可能已被删除或路径不正确。请重新上传图片')
          }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
        blob = await response.blob()
      }
      
      // 验证返回的是图片类型
      if (!blob.type || !blob.type.startsWith('image/')) {
        throw new Error('返回的不是图片文件')
      }
      
      // 从URL中提取文件名，处理URL编码
      let fileName = 'image.jpg'
      try {
        const urlParts = fileUrl.split('/')
        const lastPart = urlParts[urlParts.length - 1]
        if (lastPart) {
          // 尝试解码文件名
          fileName = decodeURIComponent(lastPart.split('?')[0]) || lastPart.split('?')[0] || 'image.jpg'
        }
      } catch (e) {
        // 解码失败，使用默认文件名
      }
      
      // 如果文件名没有扩展名，从 blob type 推断
      if (!fileName.includes('.')) {
        const ext = blob.type.split('/')[1] || 'jpg'
        fileName = `image.${ext}`
      }
      
      fileToUpload = new File([blob], fileName, { type: blob.type || 'image/jpeg' })
      isFileFromUrl = true // 标记文件是从 URL 获取的
    } catch (error) {
      console.error('从缓存路径获取文件失败:', error)
      const errorMessage = error.message || error.response?.data?.message || '请重新上传图片'
      ElMessage.warning(`无法从缓存路径获取文件: ${errorMessage}`)
      return
    }
  }
  
  // 清除之前保存的任务状态（如果有）
  localStorage.removeItem(TASK_STORAGE_KEY)
  clearSavedTaskState()
  // 重置状态
  result.value = null
  logs.value = []
  progress.value = 0
  loading.value = true
  
  const authed = await ensureAuthenticated()
  if (!authed) return

  selectedHistoryItem.value = null
  // 验证输出像素是否超过限制（10 百万像素）
  if (imageResolution.originalWidth > 0 && imageResolution.originalHeight > 0) {
    const outputWidth = imageResolution.outputWidth || imageResolution.originalWidth * form.upscale
    const outputHeight = imageResolution.outputHeight || imageResolution.originalHeight * form.upscale
    const outputMegapixels = (outputWidth * outputHeight) / 1e6
    
    if (outputMegapixels > MAX_SUBMIT_PIXELS / 1e6) {
      ElMessage.error({
        message: `输出像素超限！\n输入分辨率: ${imageResolution.originalWidth}x${imageResolution.originalHeight} px\n估计输出分辨率: ${Math.round(outputWidth)}x${Math.round(outputHeight)} px (${outputMegapixels.toFixed(2)} 百万像素)\n限制: 输出范围不超出 10 百万像素\n建议: 请减小高档大小（当前: ${form.upscale}），或使用更小的输入图片`,
        duration: 8000,
        showClose: true
      })
      loading.value = false
      return
    }
  }
  
  result.value = null
  resetQueueInfo()
  logs.value = ['开始上传图片...']
  progress.value = 5
  loading.value = true
  
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  
  const formData = new FormData()
  const seedValue = form.useRandomSeed ? -1 : (form.seed ?? 1)
  const requestPayload = {
    job_note: form.jobNote,
    enable_prompt_enhancer: form.enablePromptEnhancer,
    enable_image_prompt: form.enableImagePrompt,
    style: form.stylePreset,
    model_variant: form.modelVariant,
    output_mode: form.outputMode,
    prompt: form.prompt,
    image_hint: form.imageHint,
    a_prompt: form.positivePrompt.trim() || DEFAULT_POSITIVE_PROMPT,
    n_prompt: form.negativePrompt.trim() || DEFAULT_NEGATIVE_PROMPT,
    num_samples: form.numSamples,
    // 使用实际生效的高精倍数（可能因为像素上限被自动收缩）
    upscale: effectiveUpscale.value || form.upscale,
    edm_steps: form.steps,
    s_cfg: form.sCfg,
    seed: seedValue,
    s_stage1: form.sStage1,
    s_stage2: form.sStage2,
    sampler: form.sampler,
    s_churn: form.sChurn,
    s_noise: form.sNoise,
    linear_cfg: form.linearCfg,
    cfg_start: form.cfgStart,
    linear_stage2: form.linearStage2,
    stage2_start: form.stage2Start,
    diff_dtype: form.diffDtype,
    ae_dtype: form.aeDtype,
    color_fix_type: form.colorFix,
    model_select: form.modelSelect,
    gamma: form.gamma,
    temperature: form.temperature,
    top_p: form.topP,
    llava_question: form.llavaQuestion,
    param_preset: form.paramPreset
  }

  formData.append('image_file', fileToUpload)
  formData.append('prompt', form.prompt || '')
  formData.append('a_prompt', form.positivePrompt.trim() || DEFAULT_POSITIVE_PROMPT)
  formData.append('n_prompt', form.negativePrompt.trim() || DEFAULT_NEGATIVE_PROMPT)
  formData.append('style', form.stylePreset)
  formData.append('model_variant', form.modelVariant)
  formData.append('config', JSON.stringify(requestPayload))
  
  try {
    logs.value.push('正在上传图片并创建任务...')
    // 如果文件是从 URL 获取的，设置 withCredentials: false 避免携带过大的 cookies 导致 431 错误
    const requestConfig = {
      headers: { 'Content-Type': 'multipart/form-data' }
    }
    if (isFileFromUrl) {
      requestConfig.withCredentials = false
    }
    const response = await api.post('/ai/repaint/', formData, requestConfig)

    if (!response.data.success || !response.data.data.task_id) {
      throw new Error(response.data.message || '任务创建失败')
    }

    const taskId = response.data.data.task_id
    currentTaskId.value = taskId
    
    // 保存任务ID到localStorage，用于页面刷新后恢复
    localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify({
      taskId: taskId,
      timestamp: Date.now()
    }))
    // 初次创建任务也同步写入视图状态，方便处理中切换页面时恢复
    saveTaskStateToStorage()
    
    // 立即更新积分显示（如果后端返回了remaining_score）
    if (response.data.data.remaining_score !== undefined) {
      if (userStore.user) {
        userStore.user.count = response.data.data.remaining_score
      }
    }
    emitScoreChanged({ feature: 'REPAINT' })
    
    updateQueueInfo(response.data.data)
    if (queueInfo.inQueue) {
      logs.value.push(`任务已加入排队，当前排队 ${queueInfo.queueLength || 1} 个任务`)
      progress.value = Math.max(progress.value, 10)
    } else {
      logs.value.push('任务已创建，AI 正在重绘...')
      progress.value = 20
    }
      
      cancelPolling.value = pollTaskStatus(taskId, {
        onUpdate: (taskData) => {
          const wasQueued = queueInfo.inQueue
          updateQueueInfo(taskData)

          if (queueInfo.inQueue) {
            progress.value = Math.min(progress.value, 15)
            if (!wasQueued) {
              logs.value.push(`任务已进入重绘队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
            }
            return
          }
          
          if (wasQueued && !queueInfo.inQueue) {
            logs.value.push('排队完成，AI 已开始重绘...')
            progress.value = Math.max(progress.value, 25)
          }
          
        if (taskData.status === TaskStatus.PROCESSING && progress.value < 90) {
              progress.value = Math.min(90, progress.value + 5)
        }

        if (taskData.logs && taskData.logs.length) {
          taskData.logs.forEach((logLine) => {
            if (typeof logLine === 'string' && !logs.value.includes(logLine)) {
              logs.value.push(logLine)
            }
          })
          }
        },
        onComplete: (taskData) => {
          progress.value = 100
        const finalPath = taskData.output_path || (taskData.output_paths && taskData.output_paths[0])
        
        // 检查是否有生成的提示词，如果有则自动填入提示词框
        if (taskData.generated_prompt) {
          form.prompt = taskData.generated_prompt
          logs.value.push(`提示词已自动生成并填入: ${taskData.generated_prompt.substring(0, 50)}...`)
          ElMessage.success('提示词已自动生成并填入')
        }
        
        if (!finalPath) {
          logs.value.push('任务完成但未返回文件，请稍后在历史记录中查看')
          ElMessage.warning('任务完成，但未返回文件，请稍后重试')
    } else {
            // 保存原图路径（如果有）- 优先使用image_path，其次使用backup_path
            if (taskData.image_path) {
              originalImagePath.value = taskData.image_path
              // 如果file.value为空，设置为原图路径（作为URL字符串）
              if (!file.value) {
                file.value = taskData.image_path
              }
            } else if (taskData.backup_path) {
              originalImagePath.value = taskData.backup_path
              // 如果file.value为空，设置为备份路径（作为URL字符串）
              if (!file.value) {
                file.value = taskData.backup_path
              }
            } else {
              console.warn('[onComplete] 任务数据中没有原图路径:', taskData)
            }
            
            // 解析完成时间
            let completedAt = new Date()
            if (taskData.completed_at) {
              try {
                completedAt = new Date(taskData.completed_at)
              } catch (e) {
                console.warn('解析完成时间失败:', e)
              }
            }
            
            // 构建结果元数据
            result.value = buildRepaintMeta(finalPath, {
              completed_at: completedAt,
              fromHistory: false,
              format: taskData.format || extractExtension(finalPath) || 'png'
          })
            
            
            logs.value.push('重绘完成，文件已生成')
            ElMessage.success('重绘完成')
          }
          
          loading.value = false
        cancelPolling.value = null
          resetQueueInfo()
          fetchHistory()
          
          // 任务完成，保留localStorage以便刷新后恢复结果
          // localStorage会在用户下次提交新任务或手动清除时删除
        },
        onError: (error) => {
          progress.value = 0
        logs.value.push(`处理失败：${error.message || '未知错误'}`)
        ElMessage.error(error.message || '处理失败，请稍后再试')
          loading.value = false
        cancelPolling.value = null
          resetQueueInfo()
          
          // 清除localStorage中的任务ID（任务终止）
          localStorage.removeItem(TASK_STORAGE_KEY)
          saveTaskStateToStorage()
      }
    })
  } catch (error) {
    logs.value.push(`处理出错：${error.message || '请求异常'}`)
    ElMessage.error(error.message || '处理失败，请稍后再试')
    loading.value = false
    resetQueueInfo()
  }
}

const downloadVectorFile = async (fileMeta) => {
  if (!fileMeta) {
    ElMessage.warning('未找到可下载的文件')
    return
  }
  const normalized = normalizePath(fileMeta.download_url || fileMeta.raw_path)
  const targetUrl = resolveDownloadUrl(normalized)

  if (!targetUrl) {
    ElMessage.warning('未找到可下载的文件')
    return
  }

  try {
    // 显示下载中提示
    const loadingMessage = ElMessage({
      message: '正在下载...',
      type: 'info',
      duration: 0,
      showClose: false
    })

    // 使用 fetch 下载文件
    const response = await fetch(targetUrl)
    
    if (!response.ok) {
      throw new Error(`下载失败: ${response.status} ${response.statusText}`)
    }

    // 获取文件 blob
    const blob = await response.blob()
    
    // 从响应头或文件名中获取文件名
    const contentDisposition = response.headers.get('content-disposition')
    let fileName = fileMeta.file_name || '重绘结果'
    
    if (contentDisposition) {
      const fileNameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/)
      if (fileNameMatch && fileNameMatch[1]) {
        fileName = fileNameMatch[1].replace(/['"]/g, '')
        // 处理 URL 编码的文件名
        try {
          fileName = decodeURIComponent(fileName)
        } catch (e) {
          // 如果解码失败，使用原始文件名
        }
      }
    }
    
    // 如果没有扩展名，根据文件类型添加
    if (!fileName.includes('.')) {
      const fileExtension = fileMeta.format || 'png'
      fileName = `${fileName}.${fileExtension}`
    }

    // 创建 blob URL 并触发下载
    const blobUrl = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = fileName
    link.style.display = 'none'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    
    // 释放 blob URL
    window.URL.revokeObjectURL(blobUrl)
    
    // 关闭加载提示并显示成功消息
    loadingMessage.close()
    ElMessage.success('下载成功')
  } catch (error) {
    console.error('[downloadVectorFile] 下载失败:', error)
    ElMessage.error(`下载失败: ${error.message || '未知错误'}`)
  }
}

const transformHistoryItem = (item, index) => {
  const rawPath = item.url || item.path || ''
  const normalized = normalizePath(rawPath)
  const originalFileName = extractFileName(rawPath) || `repaint_${index}.png`
  const fileName = decodeFileName(originalFileName)
  const format = (extractExtension(originalFileName || fileName) || 'png').toLowerCase()
  const previewableExt = ['svg', 'png', 'jpg', 'jpeg', 'webp', 'bmp']
  
  // 处理原图路径
  const originalPath = item.image_path || item.original_image_path || ''
  const normalizedOriginalPath = originalPath ? normalizePath(originalPath) : ''

  // 构建下载URL（始终设置，用于下载和预览）
  const downloadUrl = resolveDownloadUrl(normalized) || normalized || rawPath

  return {
    id: `${item.task_id || item.id || index}_${fileName}`,
    task_id: item.task_id || item.id || index,
    // url 字段：如果格式可预览，设置为标准化路径；否则也设置，让 activePreviewUrl 处理
    url: normalized || rawPath,
    download_url: downloadUrl,
    raw_path: normalized || rawPath,
    file_name: fileName,
    original_file_name: originalFileName,
    format,
    status: item.status || 'completed',
    status_display: item.status_display || '已完成',
    date: item.timestamp || item.created_at ? new Date(item.timestamp || item.created_at) : null,
    completed_at: item.timestamp || item.created_at ? new Date(item.timestamp || item.created_at) : null,
    image_path: normalizedOriginalPath || originalPath,
    fromHistory: true
  }
}

const fetchHistory = async () => {
  historyLoading.value = true
  try {
    const response = await api.get('/ai/repaint/history/')
    if (!response.data.success) {
      throw new Error(response.data.message || '获取历史记录失败')
    }

    historyItems.value = response.data.data.map((item, index) =>
      transformHistoryItem(item, index)
    )
  } catch (error) {
    console.error('获取历史记录失败:', error)
    ElMessage.error(error.message || '获取历史记录失败')
  } finally {
    historyLoading.value = false
  }
}

const viewHistoryItem = (item) => {
  if (!item || [TaskStatus.PENDING, TaskStatus.PROCESSING, TaskStatus.QUEUED].includes(item.status)) {
    return
  }
  
  // 关闭抽屉
  showHistoryDrawer.value = false
  
  // 关闭抽屉
  showHistoryDrawer.value = false
  
  // 查看历史记录时，清空当前任务相关缓存（只保留配置），避免干扰下一次恢复
  currentTaskId.value = null
  progress.value = 0
  loading.value = false
  logs.value = []
  localStorage.removeItem(TASK_STORAGE_KEY)
  clearSavedTaskState()
  
  
  // item 已经是转换后的历史记录项（从 historyItems 中来的）
  // 将历史记录项转换为 result 格式，确保能正确显示
  // 优先使用 download_url（如果已经是完整URL），否则使用 raw_path 或 url
  let rawPath = item.raw_path || item.url || item.path || ''
  
  // 如果 item 已经有 download_url，直接使用它
  if (item.download_url && !rawPath) {
    rawPath = item.download_url
  }
  
  if (!rawPath) {
    ElMessage.warning('该历史记录没有输出文件')
    return
  }
  
  
  // 构建 result 对象，使用 buildRepaintMeta 确保格式一致
  result.value = buildRepaintMeta(rawPath, {
    completed_at: item.completed_at || item.date || new Date(),
    fromHistory: true,
    file_name: item.file_name || item.original_file_name,
    format: item.format // 确保 format 被正确传递
  })
  
  // 如果 item 已经有 download_url（可能是完整URL），优先使用它
  if (item.download_url && item.download_url.startsWith('http')) {
    result.value.download_url = item.download_url
  } else if (!result.value.download_url && result.value.raw_path) {
    result.value.download_url = resolveDownloadUrl(normalizePath(result.value.raw_path))
  }
  
  
  // 同时设置 selectedHistoryItem 用于其他用途
  selectedHistoryItem.value = { ...item }
  
  // 如果历史记录中有原图路径，更新原图路径
  // 优先使用 original_image_path（原始文件系统路径），由前端正确构建 URL，避免双重编码问题
  // 只有当路径能解析为有效URL时才设置，否则清空（避免无效路径导致显示问题）
  let hasValidOriginalImage = false
  
  // 优先使用 original_image_path（原始文件系统路径），如果不存在，再尝试使用 image_path
  const rawImagePath = item.original_image_path || item.image_path || ''
  
  if (rawImagePath) {
    // 如果已经是完整的URL（http/https），直接使用
    if (rawImagePath.startsWith('http://') || rawImagePath.startsWith('https://')) {
      originalImagePath.value = rawImagePath
      hasValidOriginalImage = true
    }
    // 如果是 API 路径（以 /api/ 开头），检查是否被双重编码
    // 如果包含 %25（% 的编码），说明路径被双重编码了
    else if (rawImagePath.startsWith('/api/')) {
      // 检查是否包含双重编码的迹象（%25后面跟着两位数字，但不在正常编码序列中）
      // 如果路径包含 %25 且看起来像双重编码，尝试修复
      if (rawImagePath.includes('%25')) {
        // 尝试多次解码，直到路径看起来正常
        let decoded = rawImagePath
        let decodeCount = 0
        while (decoded.includes('%25') && decodeCount < 5) {
          try {
            decoded = decodeURIComponent(decoded)
            decodeCount++
          } catch (e) {
            break
          }
        }
        // 如果解码后仍然是 /api/ 开头的路径，检查路径中是否混合了中文和编码字符
        // 如果混合了，说明路径有问题，应该使用原始文件系统路径重新构建
        if (decoded.startsWith('/api/')) {
          // 检查路径中是否包含中文字符，如果有，说明路径格式不对
          const hasChinese = /[\u4e00-\u9fa5]/.test(decoded)
          const hasEncoded = /%[0-9A-F]{2}/i.test(decoded)
          if (hasChinese && hasEncoded) {
            // 路径混合了中文和编码字符，格式不对，尝试使用原始路径重新构建
            console.warn('[viewHistoryItem] 解码后的路径格式异常（混合中文和编码字符）:', decoded)
            // 如果 original_image_path 是文件系统路径，尝试使用它重新构建
            if (item.original_image_path && !item.original_image_path.startsWith('/api/') && !item.original_image_path.startsWith('http')) {
              const normalized = normalizePath(item.original_image_path)
    const url = resolveDownloadUrl(normalized)
              if (url && url.startsWith('http')) {
                originalImagePath.value = item.original_image_path
      hasValidOriginalImage = true
    } else {
      originalImagePath.value = ''
                console.warn('[viewHistoryItem] 原始文件系统路径无法构建有效URL，清空原图路径')
              }
            } else {
              // 没有原始文件系统路径，清空
              originalImagePath.value = ''
              console.warn('[viewHistoryItem] 路径格式异常且无原始路径，清空原图路径')
            }
          } else {
            // 路径格式正常，使用解码后的路径
            originalImagePath.value = decoded
            hasValidOriginalImage = true
          }
        } else {
          // 解码后格式不对，使用原始路径
          originalImagePath.value = rawImagePath
          hasValidOriginalImage = true
          console.warn('[viewHistoryItem] 解码后路径格式不对，使用原始路径:', rawImagePath)
    }
      } else {
        // 路径看起来正常，直接使用
        originalImagePath.value = rawImagePath
        hasValidOriginalImage = true
      }
      if (hasValidOriginalImage) {
      }
    }
    // 其他情况（可能是文件系统路径），尝试解析
    else {
      const normalized = normalizePath(rawImagePath)
    const url = resolveDownloadUrl(normalized)
    // 确保URL是有效的（以http://或https://开头）
    if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
        originalImagePath.value = rawImagePath
      hasValidOriginalImage = true
    } else {
      // 路径无效，清空原图路径，让重绘结果直接显示
      originalImagePath.value = ''
      }
    }
  } else {
    // 没有原图路径，清空
    originalImagePath.value = ''
  }
  
  // 同时更新 selectedHistoryItem 的 image_path，确保一致性
  if (selectedHistoryItem.value) {
    if (hasValidOriginalImage) {
      selectedHistoryItem.value.image_path = item.image_path || item.original_image_path
    } else {
      // 如果没有有效原图，删除 image_path，避免 originalImageUrl 返回无效URL
      delete selectedHistoryItem.value.image_path
    }
  }
  
  // 重置原图加载状态
  originalImageLoaded.value = false
  originalImageError.value = false
}

// 关闭预览图（从历史记录查看的）
const closePreview = () => {
  selectedHistoryItem.value = null
  if (result.value?.fromHistory) {
    result.value = null
  }
  originalImagePath.value = ''
  originalImageLoaded.value = false
  originalImageError.value = false
}

// 发布到作品广场相关
const showPublishDialog = ref(false)
const publishing = ref(false)
const publishFormRef = ref(null)
const publishImageUrl = ref('')
const publishForm = reactive({
  title: '',
  description: '',
  category: '',
  tagsInput: '',
  tags: [],
  price: 0
})

const publishRules = {
  title: [
    { required: true, message: '请输入作品标题', trigger: 'blur' },
    { min: 1, max: 120, message: '标题长度在 1 到 120 个字符', trigger: 'blur' }
  ]
}

// 处理发布到作品广场
const handlePublishToWorks = () => {
  // 检查用户是否已登录
  if (!userStore.isAuthenticated) {
    ElMessage({
      message: '请先登录再发布作品',
      type: 'warning',
      duration: 2000
    })
    router.push('/login?redirect=' + encodeURIComponent(router.currentRoute.value.fullPath))
    return
  }

  // 获取当前显示的图片URL
  let imageUrl = ''
  
  // 从历史记录项中获取
  if (selectedHistoryItem.value) {
    const rawUrl = selectedHistoryItem.value.url || selectedHistoryItem.value.path || ''
    if (rawUrl) {
      imageUrl = getOriginalImageUrl(rawUrl)
    }
  }
  // 如果结果中有
  else if (result.value) {
    if (result.value.output_paths && result.value.output_paths.length > 0) {
      imageUrl = getOriginalImageUrl(result.value.output_paths[0])
    } else if (result.value.output_path) {
      imageUrl = getOriginalImageUrl(result.value.output_path)
    }
  }
  
  if (!imageUrl) {
    ElMessage.warning('未找到可发布的图片')
    return
  }
  
  // 设置预览图片URL（确保是完整URL）
  if (imageUrl.startsWith('/')) {
    const baseUrl = window.location.origin
    publishImageUrl.value = `${baseUrl}${imageUrl}`
  } else if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
    publishImageUrl.value = imageUrl
  } else {
    const baseUrl = window.location.origin
    publishImageUrl.value = `${baseUrl}/${imageUrl}`
  }
  
  // 重置表单
  publishForm.title = ''
  publishForm.description = ''
  publishForm.category = ''
  publishForm.tagsInput = ''
  publishForm.tags = []
  publishForm.price = 0
  
  // 打开对话框
  showPublishDialog.value = true
}

// 处理发布标签输入
const handlePublishTagsBlur = () => {
  if (publishForm.tagsInput) {
    publishForm.tags = publishForm.tagsInput
      .split(',')
      .map(tag => tag.trim())
      .filter(tag => tag.length > 0)
  } else {
    publishForm.tags = []
  }
}

// 提交发布
const handlePublishSubmit = async () => {
  if (!publishFormRef.value) return
  
  try {
    await publishFormRef.value.validate()
    
    if (!publishImageUrl.value) {
      ElMessage.error('未找到可发布的图片')
      return
    }
    
    publishing.value = true
    
    // 处理图片URL - 后端需要完整URL
    let imageUrl = publishImageUrl.value
    
    // 如果是相对路径，转换为完整URL
    if (imageUrl.startsWith('/')) {
      imageUrl = `${window.location.origin}${imageUrl}`
    } else if (!imageUrl.startsWith('http://') && !imageUrl.startsWith('https://')) {
      imageUrl = `${window.location.origin}/${imageUrl.replace(/^\/+/, '')}`
    }
    
    // 创建作品
    const workData = {
      title: publishForm.title,
      description: publishForm.description || '',
      cover_url: imageUrl,
      file_url: imageUrl,
      category: publishForm.category || '',
      tags: publishForm.tags,
      price: publishForm.price || 0,
      visibility: 'public'
    }
    
    try {
      const createRes = await api.post('/works/', workData)
      
      // 检查响应状态
      if (createRes.status === 201 || createRes.status === 200) {
        if (createRes.data && (createRes.data.success === false)) {
          const errorMsg = createRes.data.message || createRes.data.error || createRes.data.detail || '发布失败'
          console.error('[发布作品] 创建失败:', createRes.data)
          ElMessage.error(errorMsg)
        } else {
          ElMessage.success('作品发布成功，等待审核')
          
          // 重置表单
          publishForm.title = ''
          publishForm.description = ''
          publishForm.category = ''
          publishForm.tagsInput = ''
          publishForm.tags = []
          publishForm.price = 0
          publishImageUrl.value = ''
          showPublishDialog.value = false
        }
      } else {
        const errorMsg = createRes.data?.message || createRes.data?.error || createRes.data?.detail || '发布失败'
        console.error('[发布作品] 创建失败，状态码:', createRes.status, '数据:', createRes.data)
        ElMessage.error(errorMsg)
      }
    } catch (apiError) {
      console.error('[发布作品] API调用异常:', apiError)
      throw apiError
    }
  } catch (error) {
    console.error('[发布作品] 异常:', error)
    console.error('[发布作品] 错误详情:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status,
      statusText: error.response?.statusText
    })
    
    if (error.response?.data) {
      console.error('[发布作品] 响应数据:', JSON.stringify(error.response.data, null, 2))
    }
    
    let errorMsg = '发布失败'
    
    if (error.response?.data) {
      const data = error.response.data
      
      if (typeof data === 'object') {
        errorMsg = data.message || 
                   data.error || 
                   data.detail || 
                   data.non_field_errors?.[0] ||
                   (Array.isArray(data) ? data.join(', ') : null) ||
                   JSON.stringify(data)
      } else if (typeof data === 'string') {
        errorMsg = data
      }
      
      if (data && typeof data === 'object' && !data.message && !data.error && !data.detail) {
        const fieldErrors = Object.entries(data)
          .map(([field, errors]) => {
            const errorText = Array.isArray(errors) ? errors.join(', ') : String(errors)
            return `${field}: ${errorText}`
          })
          .join('; ')
        
        if (fieldErrors) {
          errorMsg = `验证失败: ${fieldErrors}`
        }
      }
    } else if (error.message && error.message !== 'validation failed') {
      errorMsg = error.message
    }
    
    ElMessage.error(errorMsg)
  } finally {
    publishing.value = false
  }
}

const handleDeleteHistory = async (item) => {
  if (!item?.task_id) {
    ElMessage.warning('缺少任务ID，无法删除')
    return
  }
  try {
    const response = await api.delete(`/ai/tasks/${item.task_id}/delete/`)
    if (!response.data.success) {
      throw new Error(response.data.message || '删除失败')
    }
      ElMessage.success('删除成功')
    if (selectedHistoryItem.value?.id === item.id) {
        selectedHistoryItem.value = null
      }
      fetchHistory()
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}

const formatDisplayDate = (date) => {
  if (!date) return '---'
  const displayDate = date instanceof Date ? date : new Date(date)
  if (Number.isNaN(displayDate.getTime())) return '---'
  return displayDate.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 恢复任务状态和原图
const restoreTaskState = async () => {
  const storageKey = TASK_STORAGE_KEY
  const savedTask = localStorage.getItem(storageKey)
  const savedViewStateRaw = localStorage.getItem(VIEW_STATE_STORAGE_KEY)

  // 先恢复本地视图状态（包括处理中）
  if (savedViewStateRaw) {
    try {
      const viewState = JSON.parse(savedViewStateRaw)
      if (viewState.originalImagePath) {
        originalImagePath.value = viewState.originalImagePath
        // 如果有原图路径，但上传框当前是空的，则用原图路径恢复上传框的预览状态
        //（和矢量化保持一致：任务完成后再次进入页面，上传框依然展示上次的原图）
        if (!file.value && typeof viewState.originalImagePath === 'string') {
          file.value = viewState.originalImagePath
        }
      }
      if (viewState.result && !result.value) {
        result.value = viewState.result
      }
      if (Array.isArray(viewState.logs) && viewState.logs.length) {
        logs.value = viewState.logs
      }
      if (typeof viewState.progress === 'number') {
        progress.value = viewState.progress
      }
      if (typeof viewState.loading === 'boolean') {
        loading.value = viewState.loading
      }
      if (viewState.taskId) {
        currentTaskId.value = viewState.taskId
      }
    } catch (e) {
      console.error('[恢复状态] Redraw视图失败:', e)
    }
  }
  
  if (savedTask) {
    try {
      const taskInfo = JSON.parse(savedTask)
      const taskId = taskInfo.taskId
      
      // 检查任务是否还在处理中
      const taskResponse = await api.get(`/ai/tasks/${taskId}/`)
      if (taskResponse.data.success && taskResponse.data.data) {
        const taskData = taskResponse.data.data
        
        // 恢复原图（如果有）- 优先使用image_path，其次使用backup_path
        // 强制设置，不管之前是否有值，并重置加载状态
        originalImageLoaded.value = false
        originalImageError.value = false
        
        if (taskData.image_path) {
          originalImagePath.value = taskData.image_path
          // 如果file.value为空，设置为原图路径（作为URL字符串）
          if (!file.value) {
            file.value = taskData.image_path
          }
        } else if (taskData.backup_path) {
          originalImagePath.value = taskData.backup_path
          // 如果file.value为空，设置为备份路径（作为URL字符串）
          if (!file.value) {
            file.value = taskData.backup_path
          }
        } else {
          console.warn('[restoreTaskState] 任务数据中没有原图路径:', taskData)
          console.warn('[restoreTaskState] taskData keys:', Object.keys(taskData))
        }
        
        // 如果任务还在处理中，恢复状态
        if ([TaskStatus.QUEUED, TaskStatus.PENDING, TaskStatus.PROCESSING].includes(taskData.status)) {
          currentTaskId.value = taskId
          loading.value = true
          progress.value = taskData.status === TaskStatus.PROCESSING ? 50 : 20
          logs.value = ['正在恢复任务状态...', `任务ID: ${taskId}`, `状态: ${taskData.status_display || taskData.status}`]
          
          // 恢复队列信息
          if (taskData.queue_info) {
            Object.assign(queueInfo, taskData.queue_info)
          }
          
          // 重新开始轮询
          cancelPolling.value = pollTaskStatus(taskId, {
            onUpdate: (updatedTaskData) => {
              const wasQueued = queueInfo.inQueue
              if (updatedTaskData.queue_info) {
                Object.assign(queueInfo, updatedTaskData.queue_info)
              }
              if (queueInfo.inQueue) {
                progress.value = Math.min(progress.value, 15)
                if (!wasQueued) {
                  logs.value.push(`任务已进入排队队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
                }
                return
              }
              if (wasQueued && !queueInfo.inQueue) {
                logs.value.push('排队结束，AI 已开始处理任务...')
                progress.value = Math.max(progress.value, 25)
              }
              
              if (updatedTaskData.status === TaskStatus.PROCESSING) {
                if (progress.value < 90) {
                  progress.value = Math.min(90, progress.value + 5)
                }
              }
            },
            onComplete: (completedTaskData) => {
              progress.value = 100
              const finalPath = completedTaskData.output_path || (completedTaskData.output_paths && completedTaskData.output_paths[0])
              
              // 检查是否有生成的提示词，如果有则自动填入提示词框
              if (completedTaskData.generated_prompt) {
                form.prompt = completedTaskData.generated_prompt
                logs.value.push(`提示词已自动生成并填入: ${completedTaskData.generated_prompt.substring(0, 50)}...`)
                ElMessage.success('提示词已自动生成并填入')
              }
              
              if (!finalPath) {
                logs.value.push('任务完成但未返回文件，请稍后在历史记录中查看')
                ElMessage.warning('任务完成，但未返回文件，请稍后重试')
              } else {
                // 保存原图路径（如果有）
                if (completedTaskData.image_path || completedTaskData.backup_path) {
                  originalImagePath.value = completedTaskData.image_path || completedTaskData.backup_path || ''
                  // 确保file.value也被设置，以便originalImageUrl能正确显示
                  if (!file.value) {
                    file.value = originalImagePath.value
                  }
                }
                
                // 解析完成时间
                let completedAt = new Date()
                if (completedTaskData.completed_at) {
                  try {
                    completedAt = new Date(completedTaskData.completed_at)
                  } catch (e) {
                    console.warn('解析完成时间失败:', e)
                  }
                }
                
                // 构建结果元数据（与handleSubmit中的onComplete相同）
                result.value = buildRepaintMeta(finalPath, {
                  completed_at: completedAt,
                  fromHistory: false,
                  format: completedTaskData.format || extractExtension(finalPath) || 'png'
                })
                
                
                logs.value.push('重绘完成，文件已生成')
                ElMessage.success('重绘完成')
              }
              
              loading.value = false
              resetQueueInfo()
              fetchHistory()
              localStorage.removeItem(storageKey)
            saveTaskStateToStorage()
            },
            onError: (error) => {
              progress.value = 0
              logs.value.push(`处理失败: ${error.message || '未知错误'}`)
              ElMessage.error(error.message || '处理失败')
              loading.value = false
              resetQueueInfo()
            // 出错时不立即清除任务ID，保留视图状态，方便查看错误
            saveTaskStateToStorage()
            }
          })
          
          ElMessage.info('已恢复正在处理的任务')
        } else if (taskData.status === TaskStatus.COMPLETED) {
          // 任务已完成，恢复结果
          const finalPath = taskData.output_path || (taskData.output_paths && taskData.output_paths[0])
          
          if (finalPath) {
            // 恢复原图（如果有）- 优先使用image_path，其次使用backup_path
            // 强制设置，不管之前是否有值
            if (taskData.image_path) {
              originalImagePath.value = taskData.image_path
              // 如果file.value为空，设置为原图路径（作为URL字符串）
              if (!file.value) {
                file.value = taskData.image_path
              }
            } else if (taskData.backup_path) {
              originalImagePath.value = taskData.backup_path
              // 如果file.value为空，设置为备份路径（作为URL字符串）
              if (!file.value) {
                file.value = taskData.backup_path
              }
            } else {
              console.warn('[restoreTaskState COMPLETED] 任务数据中没有原图路径:', taskData)
              console.warn('[restoreTaskState COMPLETED] taskData keys:', Object.keys(taskData))
            }
            
            // 解析完成时间
            let completedAt = new Date()
            if (taskData.completed_at) {
              try {
                completedAt = new Date(taskData.completed_at)
              } catch (e) {
                console.warn('解析完成时间失败:', e)
              }
            }
            
            // 构建结果元数据（使用buildRepaintMeta确保格式正确）
            result.value = buildRepaintMeta(finalPath, {
              completed_at: completedAt,
              fromHistory: false,
              format: taskData.format || extractExtension(finalPath) || 'png'
            })
            
            progress.value = 100
            loading.value = false
            currentTaskId.value = taskId
            logs.value = ['任务已完成']
            
            // 重置原图加载状态，让原图重新加载
            originalImageLoaded.value = false
            originalImageError.value = false
            
            ElMessage.success('已恢复已完成的任务结果')
          } else {
            logs.value = ['任务已完成但未找到结果文件']
          }
          localStorage.removeItem(TASK_STORAGE_KEY)
          saveTaskStateToStorage()
        } else {
          localStorage.removeItem(storageKey)
        }
      }
    } catch (error) {
      console.error('恢复任务状态失败:', error)
      // 出错时不强制清除 storageKey，下次进入页面时仍可重试
      saveTaskStateToStorage()
    }
  }
}

onMounted(() => {
  // 判断是否为本浏览器会话首次打开 AI 重绘页面
  const isFirstVisitThisSession = !sessionStorage.getItem(PAGE_LOADED_KEY)
  if (isFirstVisitThisSession) {
    // 标记本会话已访问过
    sessionStorage.setItem(PAGE_LOADED_KEY, 'true')
    // 浏览器重启 / 首次打开时，清空持久化缓存（任务ID + 视图状态）
    localStorage.removeItem(TASK_STORAGE_KEY)
    clearSavedTaskState()
  }

  // 恢复配置与历史记录
  restoreConfig()
  fetchHistory()
  // 同一会话内允许在功能间切换时恢复任务状态
  restoreTaskState()
})

// 组件激活时恢复任务状态
onActivated(() => {
  restoreTaskState()
})

onBeforeUnmount(() => {
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  // 清理原图的 object URL
  if (file.value instanceof File && originalImageUrl.value) {
    URL.revokeObjectURL(originalImageUrl.value)
  }
})
</script>

<style scoped>
.checkbox-row :deep(.el-checkbox) {
  align-items: flex-start;
}

.checkbox-row :deep(.el-checkbox__label) {
  white-space: normal;
  line-height: 1.4;
}

.checkbox-row :deep(.el-checkbox.is-checked .el-checkbox__label) {
  color: #475569;
}

.ai-feature {
  width: 100%;
  display: flex;
  flex-direction: column;
}

/* 紧凑标题样式 */
.compact-header :deep(.feature-header) {
  padding: 12px 16px;
  margin-bottom: 0 !important;
}

.compact-header {
  margin-bottom: 0 !important;
}

.compact-header :deep(.header-content) {
  gap: 8px;
}

.compact-header :deep(.icon-wrapper) {
  width: 36px;
  height: 36px;
}

.compact-header :deep(.feature-icon) {
  font-size: 18px;
}

.compact-header :deep(.header-text h1) {
  font-size: 16px;
  line-height: 1.2;
}

.compact-header :deep(.header-text p) {
  font-size: 11px;
  line-height: 1.3;
  margin-top: 2px;
}

.compact-header :deep(.header-actions .el-tag) {
  font-size: 11px;
  padding: 4px 8px;
}

.glass-card {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.1) 100%);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 16px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.12),
    0 2px 8px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.glass-card:hover {
  transform: translateY(-2px);
  box-shadow: 
    0 12px 40px rgba(0, 0, 0, 0.15),
    0 4px 12px rgba(0, 0, 0, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  border-color: rgba(255, 255, 255, 0.35);
}

.format-group :deep(.el-radio-button__inner) {
  width: 100px;
  text-align: center;
}

.vector-result-card {
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 400px;
}

.result-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 400px;
}

.fill-area {
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: stretch;
  justify-content: center;
}

.vector-preview {
  border: 1px dashed var(--border-color);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.9);
  padding: 16px;
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.vector-preview-image {
  width: 100%;
  height: 100%;
  border-radius: 12px;
  border: 1px solid var(--border-color);
  object-fit: contain;
  max-height: none;
}

.before-after-container {
  width: 100%;
  height: 100%;
  display: flex;
}

.before-after-container :deep(.before-after-wrapper) {
  width: 100%;
  min-height: 0;
  flex: 1;
  height: 100%;
}

.before-after-wrapper {
  width: 100%;
  min-height: 400px;
}

.vector-preview-fallback {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 200px;
  color: #6b7280;
  gap: 8px;
}

.hover-lift {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.hover-lift:hover {
  transform: translateY(-4px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
}

.tips-card {
  font-size: 13px;
}

.repaint-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.repaint-form :deep(.el-form-item__label) {
  font-weight: 600;
  color: #475569;
  margin-bottom: 8px;
  font-size: 14px;
}

.repaint-form :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.repaint-form :deep(.el-input__wrapper:hover) {
  border-color: rgba(99, 102, 241, 0.4);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.15);
}

.repaint-form :deep(.el-input__wrapper.is-focus) {
  border-color: rgba(99, 102, 241, 0.6);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.2);
}

.repaint-form :deep(.el-textarea__inner) {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.repaint-form :deep(.el-textarea__inner:hover) {
  border-color: rgba(99, 102, 241, 0.4);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.15);
}

.repaint-form :deep(.el-textarea__inner:focus) {
  border-color: rgba(99, 102, 241, 0.6);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.2);
}

.repaint-form :deep(.el-select .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 10px;
}

.repaint-form :deep(.el-checkbox) {
  color: #475569;
}

.repaint-form :deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background: #4876ff;
  border-color: #4876ff;
}

.modern-submit-btn {
  background: #4876ff;
  border: none;
  border-radius: 9999px !important;
  box-shadow: 
    0 8px 24px rgba(72, 118, 255, 0.4),
    0 4px 12px rgba(72, 118, 255, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 600;
  letter-spacing: 0.5px;
  position: relative;
  overflow: hidden;
}

.modern-submit-btn :deep(*) {
  border-radius: 9999px !important;
}

.modern-submit-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.5s ease;
}

.modern-submit-btn:hover:not(:disabled) {
  transform: translateY(-3px);
  background: #3a62e0;
  box-shadow: 
    0 12px 32px rgba(72, 118, 255, 0.5),
    0 6px 16px rgba(72, 118, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
}

.modern-submit-btn:hover:not(:disabled)::before {
  left: 100%;
}

.modern-submit-btn:active:not(:disabled) {
  transform: translateY(-1px);
}

.form-section {
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 14px;
  padding: 20px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.15) 0%, rgba(255, 255, 255, 0.08) 100%);
  backdrop-filter: blur(10px);
  margin-bottom: 20px;
  box-shadow: 
    0 4px 16px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  transition: all 0.3s ease;
}

.form-section:hover {
  border-color: rgba(255, 255, 255, 0.3);
  box-shadow: 
    0 6px 20px rgba(0, 0, 0, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.25);
}

.section-header {
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.15);
}

.section-header h4 {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
  background: linear-gradient(135deg, #1e293b 0%, #475569 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.3px;
}

.section-header p {
  font-size: 13px;
  color: #64748b;
  line-height: 1.5;
}

.collapsible-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  cursor: pointer;
  user-select: none;
}

.collapse-indicator {
  transition: transform 0.2s ease;
  transform: rotate(180deg);
  color: #6b7280;
}

.collapse-indicator.is-open {
  transform: rotate(0deg);
}

.section-body {
  border-top: 1px dashed var(--border-color);
  padding-top: 12px;
  margin-top: 12px;
}

.seed-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.toggle-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

@media (min-width: 768px) {
  .toggle-row {
    flex-direction: row;
    align-items: center;
  }
}

.advanced-section {
  background: rgba(255, 255, 255, 0.6) !important;
}

.advanced-section :deep(.el-collapse) {
  background: transparent !important;
}

.advanced-section :deep(.el-collapse-item) {
  background: transparent !important;
}

.advanced-section :deep(.el-collapse-item__wrap) {
  background: transparent !important;
}

.advanced-section :deep(.el-collapse-item__header) {
  font-size: 15px;
  font-weight: 600;
  padding: 12px 16px;
  border-bottom: 1px dashed var(--border-color);
  background: transparent !important;
}

.advanced-section :deep(.el-collapse-item__content) {
  padding: 16px;
  background: transparent !important;
}

.advanced-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.params-scroll {
  scrollbar-width: thin;
  scrollbar-color: rgba(0, 0, 0, 0.2) transparent;
}

.params-scroll::-webkit-scrollbar {
  width: 6px;
}

.params-scroll::-webkit-scrollbar-track {
  background: transparent;
}

.params-scroll::-webkit-scrollbar-thumb {
  background-color: rgba(0, 0, 0, 0.2);
  border-radius: 3px;
}

.params-scroll::-webkit-scrollbar-thumb:hover {
  background-color: rgba(0, 0, 0, 0.3);
}

/* 右侧参数区域优化 */
.repaint-form .form-section {
  margin-bottom: 12px;
}

.repaint-form .form-section:last-child {
  margin-bottom: 0;
}

/* 优化表单项间距 */
.repaint-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.repaint-form :deep(.el-form-item:last-child) {
  margin-bottom: 0;
}

/* 上传文件区域自定义滚动条 - 细且美观，不破坏布局 */
.upload-scroll-area {
  scrollbar-width: thin;
  scrollbar-color: rgba(255, 255, 255, 0.3) transparent;
}

.upload-scroll-area::-webkit-scrollbar {
  width: 6px;
}

.upload-scroll-area::-webkit-scrollbar-track {
  background: transparent;
  border-radius: 3px;
}

.upload-scroll-area::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
  transition: background 0.2s ease;
}

.upload-scroll-area::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

/* 高级参数按钮式选择样式 */
.advanced-params-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.15);
}

.param-category {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.param-category-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  user-select: none;
}

.param-category-title {
  font-size: 14px;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  padding: 0;
}

.collapsible-category .collapse-indicator {
  transition: transform 0.2s ease;
  transform: rotate(180deg);
  color: #6b7280;
}

.collapsible-category .collapse-indicator.is-open {
  transform: rotate(0deg);
}

.param-category-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.param-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.slider-category {
  gap: 18px;
}

.slider-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 4px 0 8px;
}

.slider-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: #1f2937;
}

.slider-group :deep(.el-slider__runway) {
  height: 6px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.3);
}

.slider-group :deep(.el-slider__bar) {
  background: #4876ff;
}

.slider-group :deep(.el-slider__button) {
  border-color: #4876ff;
}

.slider-input {
  width: 100%;
  margin-top: 6px;
}

.slider-input :deep(.el-input-number) {
  width: 100%;
}

.slider-input :deep(.el-input-number__decrease),
.slider-input :deep(.el-input-number__increase) {
  background: rgba(255, 255, 255, 0.8);
}

.param-header {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 4px;
}

.param-title {
  font-size: 13px;
  font-weight: 500;
  color: #475569;
}

.param-help-icon {
  font-size: 14px;
  color: #94a3b8;
  cursor: help;
}

.button-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.param-button {
  flex: 1;
  min-width: 60px;
  padding: 8px 12px;
  font-size: 13px;
  font-weight: 500;
  color: #475569;
  background: rgba(255, 255, 255, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;
  white-space: normal;
  line-height: 1.4;
}

.param-button:hover {
  background: rgba(255, 255, 255, 0.5);
  border-color: rgba(255, 255, 255, 0.6);
  transform: translateY(-1px);
}

.param-button.active {
  background: #4876ff;
  color: #ffffff;
  border-color: #4876ff;
  box-shadow: 0 2px 8px rgba(72, 118, 255, 0.3);
  font-weight: 600;
}

.param-button.active:hover {
  background: #3a62e0;
  box-shadow: 0 4px 12px rgba(72, 118, 255, 0.4);
}

.toggle-button {
  min-width: 80px;
}

.panel-switch {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px 16px;
}

@media (max-width: 1024px) {
  .panel-switch {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .panel-switch {
    grid-template-columns: repeat(1, minmax(0, 1fr));
  }
}

.panel-switch-button {
  width: 100%;
  min-width: 0;
  padding: 10px 12px;
  font-size: 13px;
  font-weight: 600;
  color: #475569;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.panel-switch-button:hover {
  border-color: rgba(72, 118, 255, 0.8);
  color: #4876ff;
}

.panel-switch-button.active {
  background: #4876ff;
  border-color: #4876ff;
  color: #ffffff;
  box-shadow: 0 2px 6px rgba(72, 118, 255, 0.3);
}

.panel-content {
  width: 100%;
}

.compact-form-item {
  margin-bottom: 12px;
}

.prompt-panel-form {
  gap: 12px;
}

.compact-form-item :deep(.el-form-item__label) {
  font-size: 12px;
  font-weight: 500;
  color: #1f2937;
  margin-bottom: 4px;
}

.compact-form-item :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 10px;
  min-height: 48px;
  transition: all 0.3s ease;
}

.compact-form-item :deep(.el-input__wrapper .el-input__inner) {
  color: #000000;
  font-weight: 500;
}

.compact-form-item :deep(.el-input__wrapper .el-input__inner::placeholder) {
  color: #1f2937;
  opacity: 0.9;
}

.compact-form-item :deep(.el-input__wrapper:hover) {
  border-color: rgba(99, 102, 241, 0.4);
  background: rgba(255, 255, 255, 0.25);
}

.compact-form-item :deep(.el-input__wrapper.is-focus) {
  border-color: rgba(99, 102, 241, 0.6);
  background: rgba(255, 255, 255, 0.3);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.15);
}

.compact-form-item :deep(.el-textarea__inner) {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 10px;
  font-size: 14px;
  color: #000000;
  font-weight: 500;
  min-height: 100px;
  padding: 12px 14px;
  line-height: 1.6;
  transition: all 0.3s ease;
  resize: vertical;
}

.compact-form-item :deep(.el-textarea__inner::placeholder) {
  color: #1f2937;
  opacity: 0.9;
}

.compact-form-item :deep(.el-textarea__inner:hover) {
  border-color: rgba(99, 102, 241, 0.4);
  background: rgba(255, 255, 255, 0.25);
}

.compact-form-item :deep(.el-textarea__inner:focus) {
  border-color: rgba(99, 102, 241, 0.6);
  background: rgba(255, 255, 255, 0.3);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.15);
}

.prompt-input :deep(.el-textarea__inner::placeholder) {
  color: #1f2937;
  opacity: 0.9;
}

.seed-control-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.seed-input {
  width: 100%;
  margin-top: 6px;
}

.seed-input :deep(.el-input__inner::placeholder) {
  color: #475569;
  opacity: 0.8;
}

.seed-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  color: #1f2937;
}

.seed-actions :deep(.el-checkbox),
.seed-actions :deep(.el-checkbox__label) {
  color: #1f2937;
}

.seed-regenerate-btn {
  color: #1f2937 !important;
}

.seed-regenerate-btn span {
  color: inherit !important;
}

.seed-regenerate-btn:hover {
  color: #111827 !important;
}

.button-stack :deep(.el-button + .el-button) {
  margin-left: 0 !important;
}

.button-stack :deep(.el-button) {
  width: 100%;
}

.reset-btn {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  color: #1f2937;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(255, 255, 255, 0.5);
  border-radius: 9999px !important;
  box-shadow:
    0 6px 18px rgba(15, 23, 42, 0.12),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  padding: 0;
}

.reset-btn :deep(*) {
  border-radius: 9999px !important;
}

/* 历史记录触发按钮样式 */
.history-trigger-btn {
  color: #ffffff;
  font-weight: 500;
  transition: all 0.3s ease;
  position: relative;
  z-index: 20;
  border-radius: 9999px !important;
  background: #4876ff !important;
  padding: 6px 14px !important;
  box-shadow: 0 2px 8px rgba(72, 118, 255, 0.3);
}

.history-trigger-btn :deep(*) {
  border-radius: 9999px !important;
}

.history-trigger-btn:hover {
  color: #ffffff;
  background: #3a62e0 !important;
  border-radius: 9999px !important;
  box-shadow: 0 4px 12px rgba(72, 118, 255, 0.4);
}

/* 历史记录抽屉样式 - 在处理结果容器内 */
.history-drawer-inner {
  background: transparent !important;
  background-color: transparent !important;
  --el-drawer-bg-color: transparent !important;
}

.history-drawer-inner :deep(.el-drawer),
.history-drawer-inner.el-drawer {
  position: absolute !important;
  top: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  height: 100% !important;
  background: transparent !important;
  background-color: transparent !important;
  --el-drawer-bg-color: transparent !important;
  box-shadow: -4px 0 16px rgba(0, 0, 0, 0.15);
  z-index: 5;
}

.history-drawer-inner :deep(.el-drawer *) {
  --el-drawer-bg-color: transparent !important;
}

.history-drawer-inner :deep(.el-overlay) {
  position: absolute !important;
  top: 0 !important;
  left: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  z-index: 4;
  background: transparent !important;
  background-color: transparent !important;
  pointer-events: none !important;
}

.history-drawer-inner :deep(.el-drawer__body) {
  padding: 0 !important;
  height: 100% !important;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: transparent !important;
  background-color: transparent !important;
}

.history-drawer-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.reset-btn :deep(.el-button__inner) {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 12px 0;
}

.reset-btn :deep(.el-button__text),
.reset-btn :deep(span) {
  color: inherit;
  font-weight: 600;
}

.reset-btn:hover {
  color: #111827;
  background: rgba(255, 255, 255, 0.95);
  border-color: rgba(255, 255, 255, 0.7);
  box-shadow:
    0 10px 22px rgba(15, 23, 42, 0.18),
    inset 0 1px 0 rgba(255, 255, 255, 0.45);
}
</style>
