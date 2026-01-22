/**
 * NanoBanana Tech Web - API调用封装
 */

const API_BASE = '/api';

/**
 * API客户端
 */
const api = {
    /**
     * 上传文档
     * @param {File} file
     * @returns {Promise<Object>}
     */
    async uploadDocument(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '上传失败');
        }

        return response.json();
    },

    /**
     * 获取Methodology风格列表
     * @returns {Promise<Object>}
     */
    async getMethodologyStyles() {
        const response = await fetch(`${API_BASE}/methodology/styles`);
        if (!response.ok) {
            throw new Error('获取风格列表失败');
        }
        return response.json();
    },

    /**
     * 生成传统4种图
     * @param {string} documentId
     * @param {string[]} figureIds
     * @returns {Promise<Object>}
     */
    async generateTraditional(documentId, figureIds = null) {
        const response = await fetch(`${API_BASE}/traditional/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                document_id: documentId,
                figure_ids: figureIds,
            }),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '生成失败');
        }

        return response.json();
    },

    /**
     * 生成Methodology图
     * @param {string} documentId
     * @param {string} styleId
     * @param {Object} customOptions
     * @returns {Promise<Object>}
     */
    async generateMethodology(documentId, styleId, customOptions = null) {
        const response = await fetch(`${API_BASE}/methodology/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                document_id: documentId,
                style_id: styleId,
                custom_options: customOptions,
            }),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '生成失败');
        }

        return response.json();
    },

    /**
     * 查询任务状态
     * @param {string} taskId
     * @returns {Promise<Object>}
     */
    async getTaskStatus(taskId) {
        const response = await fetch(`${API_BASE}/tasks/${taskId}`);
        if (!response.ok) {
            throw new Error('查询任务状态失败');
        }
        return response.json();
    },

    /**
     * 获取图片URL
     * @param {string} taskId
     * @param {string} figureId
     * @returns {string}
     */
    getImageUrl(taskId, figureId) {
        return `${API_BASE}/tasks/${taskId}/result/${figureId}`;
    },
};
