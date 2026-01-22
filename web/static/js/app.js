/**
 * NanoBanana Tech Web - 主应用逻辑
 */

// 应用状态
const state = {
    documentId: null,
    documentInfo: null,
    selectedMode: null,  // 'traditional' | 'methodology'
    selectedStyle: null,
    currentTaskId: null,
    methodologyStyles: [],
};

// DOM元素引用
const elements = {
    uploadZone: null,
    fileInput: null,
    uploadStatus: null,
    step2: null,
    step3: null,
    step4: null,
    traditionalPanel: null,
    methodologyPanel: null,
    styleGrid: null,
    progressSection: null,
    resultSection: null,
    progressBar: null,
    progressStatus: null,
    progressPercent: null,
    progressDetail: null,
    resultGallery: null,
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initElements();
    initUpload();
    loadMethodologyStyles();
});

/**
 * 初始化DOM元素引用
 */
function initElements() {
    elements.uploadZone = document.getElementById('uploadZone');
    elements.fileInput = document.getElementById('fileInput');
    elements.uploadStatus = document.getElementById('uploadStatus');
    elements.step2 = document.getElementById('step2');
    elements.step3 = document.getElementById('step3');
    elements.step4 = document.getElementById('step4');
    elements.traditionalPanel = document.getElementById('traditionalPanel');
    elements.methodologyPanel = document.getElementById('methodologyPanel');
    elements.styleGrid = document.getElementById('styleGrid');
    elements.progressSection = document.getElementById('progressSection');
    elements.resultSection = document.getElementById('resultSection');
    elements.progressBar = document.getElementById('progressBar');
    elements.progressStatus = document.getElementById('progressStatus');
    elements.progressPercent = document.getElementById('progressPercent');
    elements.progressDetail = document.getElementById('progressDetail');
    elements.resultGallery = document.getElementById('resultGallery');
}

/**
 * 初始化上传功能
 */
function initUpload() {
    // 文件选择
    elements.fileInput.addEventListener('change', handleFileSelect);

    // 拖拽上传
    elements.uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        elements.uploadZone.classList.add('drag-over');
    });

    elements.uploadZone.addEventListener('dragleave', () => {
        elements.uploadZone.classList.remove('drag-over');
    });

    elements.uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        elements.uploadZone.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });
}

/**
 * 处理文件选择
 */
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

/**
 * 处理上传文件
 */
async function handleFile(file) {
    // 验证文件类型
    const validTypes = ['.txt', '.md', '.pdf'];
    const ext = '.' + file.name.split('.').pop().toLowerCase();
    if (!validTypes.includes(ext)) {
        alert('不支持的文件格式，请上传 TXT、MD 或 PDF 文件');
        return;
    }

    try {
        // 显示上传中状态
        elements.uploadZone.innerHTML = `
            <div class="upload-icon">⏳</div>
            <div class="upload-text">上传中...</div>
        `;

        // 上传文件
        const result = await api.uploadDocument(file);

        // 保存状态
        state.documentId = result.document_id;
        state.documentInfo = result;

        // 显示上传成功状态
        elements.uploadZone.style.display = 'none';
        elements.uploadStatus.style.display = 'flex';
        document.getElementById('statusFilename').textContent = result.filename;
        document.getElementById('statusWordCount').textContent = result.word_count;
        document.getElementById('statusLanguage').textContent =
            result.detected_language === 'zh' ? '中文' : '英文';

        // 显示下一步
        elements.step2.style.display = 'block';
        elements.step2.scrollIntoView({ behavior: 'smooth' });

    } catch (error) {
        alert('上传失败: ' + error.message);
        resetUploadZone();
    }
}

/**
 * 重置上传区域
 */
function resetUploadZone() {
    elements.uploadZone.innerHTML = `
        <div class="upload-icon">📄</div>
        <div class="upload-text">拖拽或点击上传 TXT / MD / PDF 文件</div>
        <div class="upload-hint">支持论文、研究想法、技术文档等</div>
    `;
    elements.uploadZone.style.display = 'block';
}

/**
 * 清除上传
 */
function clearUpload() {
    state.documentId = null;
    state.documentInfo = null;
    elements.uploadStatus.style.display = 'none';
    elements.step2.style.display = 'none';
    elements.step3.style.display = 'none';
    elements.step4.style.display = 'none';
    resetUploadZone();
    elements.fileInput.value = '';
}

/**
 * 选择生成模式
 */
function selectMode(mode) {
    state.selectedMode = mode;

    // 更新模式卡片样式
    document.querySelectorAll('.mode-card').forEach(card => {
        card.classList.remove('selected');
    });
    document.getElementById(mode === 'traditional' ? 'modeTraditional' : 'modeMethodology')
        .classList.add('selected');

    // 显示对应的配置面板
    elements.traditionalPanel.style.display = mode === 'traditional' ? 'block' : 'none';
    elements.methodologyPanel.style.display = mode === 'methodology' ? 'block' : 'none';

    // 显示步骤3
    elements.step3.style.display = 'block';
    elements.step3.scrollIntoView({ behavior: 'smooth' });
}

/**
 * 加载Methodology风格列表
 */
async function loadMethodologyStyles() {
    try {
        const result = await api.getMethodologyStyles();
        state.methodologyStyles = result.styles;
        renderStyleGrid();
    } catch (error) {
        console.error('加载风格列表失败:', error);
    }
}

/**
 * 渲染风格网格
 */
function renderStyleGrid() {
    const icons = {
        'paradigm_shift': '🔄',
        'coupled_framework': '🏗️',
        'rssg_architecture': '🧠',
        'multi_agent': '🤖',
        'atlas_routing': '🔀',
        'environmental_assessment': '🌍',
        'semc_medical': '🏥',
    };

    elements.styleGrid.innerHTML = state.methodologyStyles.map(style => `
        <div class="style-card" data-style-id="${style.id}" onclick="selectStyle('${style.id}')">
            <div class="style-preview">${icons[style.id] || '📊'}</div>
            <div class="style-name-zh">${style.name_zh}</div>
            <div class="style-name-en">${style.name_en}</div>
            <div class="style-desc">${style.description}</div>
        </div>
    `).join('');
}

/**
 * 选择风格
 */
function selectStyle(styleId) {
    state.selectedStyle = styleId;

    // 更新风格卡片样式
    document.querySelectorAll('.style-card').forEach(card => {
        card.classList.remove('selected');
    });
    document.querySelector(`[data-style-id="${styleId}"]`).classList.add('selected');

    // 启用生成按钮
    document.getElementById('methodologyGenerateBtn').disabled = false;
}

/**
 * 开始传统图生成
 */
async function startTraditionalGeneration() {
    if (!state.documentId) {
        alert('请先上传文档');
        return;
    }

    try {
        const result = await api.generateTraditional(state.documentId);
        state.currentTaskId = result.task_id;
        showProgressSection();
        pollTaskStatus();
    } catch (error) {
        alert('生成失败: ' + error.message);
    }
}

/**
 * 开始Methodology图生成
 */
async function startMethodologyGeneration() {
    if (!state.documentId) {
        alert('请先上传文档');
        return;
    }
    if (!state.selectedStyle) {
        alert('请选择一种风格');
        return;
    }

    try {
        const result = await api.generateMethodology(state.documentId, state.selectedStyle);
        state.currentTaskId = result.task_id;
        showProgressSection();
        pollTaskStatus();
    } catch (error) {
        alert('生成失败: ' + error.message);
    }
}

/**
 * 显示进度区域
 */
function showProgressSection() {
    elements.step4.style.display = 'block';
    elements.progressSection.style.display = 'block';
    elements.resultSection.style.display = 'none';
    elements.progressBar.style.width = '0%';
    elements.progressPercent.textContent = '0%';
    elements.progressDetail.textContent = '正在准备...';
    elements.step4.scrollIntoView({ behavior: 'smooth' });
}

/**
 * 轮询任务状态
 */
async function pollTaskStatus() {
    if (!state.currentTaskId) return;

    try {
        const status = await api.getTaskStatus(state.currentTaskId);

        // 更新进度
        elements.progressBar.style.width = `${status.progress.percent}%`;
        elements.progressPercent.textContent = `${Math.round(status.progress.percent)}%`;
        elements.progressDetail.textContent = status.progress.current_figure || '处理中...';

        if (status.status === 'completed') {
            elements.progressStatus.textContent = '生成完成';
            showResults(status.results);
        } else if (status.status === 'failed') {
            elements.progressStatus.textContent = '生成失败';
            elements.progressDetail.textContent = status.error || '未知错误';
        } else {
            // 继续轮询
            setTimeout(pollTaskStatus, 2000);
        }

    } catch (error) {
        console.error('查询状态失败:', error);
        setTimeout(pollTaskStatus, 3000);
    }
}

/**
 * 显示生成结果
 */
function showResults(results) {
    elements.resultSection.style.display = 'block';
    elements.progressSection.style.display = 'none';

    elements.resultGallery.innerHTML = results.map(result => `
        <div class="result-item ${result.status === 'failed' ? 'failed' : ''}"
             onclick="showImageModal('${result.url}', '${result.filename}')">
            <img src="${result.url}" alt="${result.figure_id}"
                 onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>❌</text></svg>'">
            <div class="overlay">
                <div class="overlay-title">${result.filename}</div>
                <div class="overlay-status">${result.status === 'success' ? '✓ 成功' : '✗ 失败'}</div>
            </div>
        </div>
    `).join('');
}

/**
 * 显示图片预览模态框
 */
function showImageModal(url, title) {
    const modal = document.getElementById('imageModal');
    const img = document.getElementById('modalImage');
    const titleEl = document.getElementById('modalTitle');

    img.src = url;
    titleEl.textContent = title;
    modal.classList.add('active');

    // 保存当前图片URL供下载使用
    modal.dataset.currentUrl = url;
    modal.dataset.currentTitle = title;
}

/**
 * 关闭模态框
 */
function closeModal() {
    document.getElementById('imageModal').classList.remove('active');
}

/**
 * 下载当前预览的图片
 */
function downloadImage() {
    const modal = document.getElementById('imageModal');
    const url = modal.dataset.currentUrl;
    const title = modal.dataset.currentTitle;

    const a = document.createElement('a');
    a.href = url;
    a.download = title;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

/**
 * 下载全部图片
 */
async function downloadAll() {
    const items = document.querySelectorAll('.result-item:not(.failed)');
    for (const item of items) {
        const img = item.querySelector('img');
        const filename = item.querySelector('.overlay-title').textContent;

        const a = document.createElement('a');
        a.href = img.src;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);

        // 延迟避免浏览器阻止多次下载
        await new Promise(r => setTimeout(r, 500));
    }
}

/**
 * 重新开始
 */
function resetAll() {
    state.documentId = null;
    state.documentInfo = null;
    state.selectedMode = null;
    state.selectedStyle = null;
    state.currentTaskId = null;

    elements.uploadStatus.style.display = 'none';
    elements.step2.style.display = 'none';
    elements.step3.style.display = 'none';
    elements.step4.style.display = 'none';

    document.querySelectorAll('.mode-card').forEach(card => {
        card.classList.remove('selected');
    });
    document.querySelectorAll('.style-card').forEach(card => {
        card.classList.remove('selected');
    });

    document.getElementById('methodologyGenerateBtn').disabled = true;
    resetUploadZone();
    elements.fileInput.value = '';

    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * 显示帮助
 */
function showHelp() {
    document.getElementById('helpModal').classList.add('active');
}

/**
 * 关闭帮助模态框
 */
function closeHelpModal() {
    document.getElementById('helpModal').classList.remove('active');
}
