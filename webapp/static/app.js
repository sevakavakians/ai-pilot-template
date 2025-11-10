// HR Analytics Dashboard JavaScript

class HRAnalyticsDashboard {
    constructor() {
        this.apiBaseUrl = 'http://localhost:8000';
        this.interviewerData = null;
        this.currentInterviewer = null;
        this.keywordAnalysisData = null;
        this.selectedJobPositions = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkApiHealth();
        this.setupDragAndDrop();
        this.loadJobPositions();
        this.setupMultiselectCloseHandler();
    }

    // API Health Check
    async checkApiHealth() {
        try {
            const response = await axios.get(`${this.apiBaseUrl}/api/health`);
            this.updateConnectionStatus(true);
            
            // If data is already loaded, show dashboard
            if (response.data.candidacy_data_loaded || response.data.evaluation_data_loaded || response.data.interviewer_data_loaded) {
                this.showDashboard();
                this.loadAnalysisData();
                if (response.data.interviewer_data_loaded) {
                    this.loadInterviewerData();
                }
            }
        } catch (error) {
            this.updateConnectionStatus(false);
            this.showNotification('APIサーバーに接続できません', 'error');
        }
    }

    // Update connection status indicator
    updateConnectionStatus(isConnected) {
        const indicator = document.getElementById('status-indicator');
        const dot = indicator.querySelector('.status-dot');
        const text = indicator.querySelector('.status-text');
        
        if (isConnected) {
            dot.classList.add('connected');
            text.textContent = '接続済み';
        } else {
            dot.classList.remove('connected');
            text.textContent = '未接続';
        }
    }

    // Setup event listeners
    setupEventListeners() {
        // File upload listeners
        document.getElementById('candidacy-file').addEventListener('change', (e) => {
            this.handleFileUpload(e, 'candidacy');
        });

        document.getElementById('evaluation-file').addEventListener('change', (e) => {
            this.handleFileUpload(e, 'evaluation');
        });

        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchTab(e.target.dataset.tab);
            });
        });

        // Keyword analysis event listeners
        document.getElementById('analyze-keywords-btn')?.addEventListener('click', () => {
            this.analyzeSelectedInterviewerKeywords();
        });

        document.getElementById('precompute-keywords-btn')?.addEventListener('click', () => {
            this.precomputeKeywordAnalysis();
        });

        document.getElementById('show-comparison-btn')?.addEventListener('click', () => {
            this.showKeywordComparison();
        });
    }

    // Setup drag and drop functionality
    setupDragAndDrop() {
        const uploadAreas = document.querySelectorAll('.upload-area');
        
        uploadAreas.forEach(area => {
            area.addEventListener('dragover', (e) => {
                e.preventDefault();
                area.classList.add('dragover');
            });

            area.addEventListener('dragleave', (e) => {
                e.preventDefault();
                area.classList.remove('dragover');
            });

            area.addEventListener('drop', (e) => {
                e.preventDefault();
                area.classList.remove('dragover');
                
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    const type = area.id.includes('candidacy') ? 'candidacy' : 'evaluation';
                    const fileInput = document.getElementById(`${type}-file`);
                    fileInput.files = files;
                    this.handleFileUpload({ target: fileInput }, type);
                }
            });
        });
    }

    // Handle file upload
    async handleFileUpload(event, type) {
        const file = event.target.files[0];
        if (!file) return;

        this.showLoading(true);
        
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post(
                `${this.apiBaseUrl}/api/upload/${type}`,
                formData,
                {
                    headers: {
                        'Content-Type': 'multipart/form-data'
                    }
                }
            );

            this.updateUploadStatus(type, 'success', response.data.message);
            this.showNotification(`${file.name} のアップロードが完了しました`, 'success');
            
            // Show dashboard if not already visible
            this.showDashboard();
            
            // Load analysis data
            setTimeout(() => {
                this.loadAnalysisData();
            }, 1000);

        } catch (error) {
            const errorMessage = error.response?.data?.detail || 'ファイルのアップロードに失敗しました';
            this.updateUploadStatus(type, 'error', errorMessage);
            this.showNotification(errorMessage, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    // Update upload status
    updateUploadStatus(type, status, message) {
        const statusElement = document.getElementById(`${type}-status`);
        statusElement.className = `upload-status ${status}`;
        statusElement.textContent = message;
    }

    // Show/hide loading overlay
    showLoading(show) {
        const overlay = document.getElementById('loading-overlay');
        overlay.style.display = show ? 'flex' : 'none';
    }

    // Show dashboard section
    showDashboard() {
        document.getElementById('dashboard-section').style.display = 'block';
    }

    // Load analysis data and update dashboard
    async loadAnalysisData() {
        try {
            // Load candidacy analysis for summary cards and charts only
            try {
                const params = this.selectedJobPositions.length > 0 ? { job_positions: this.selectedJobPositions.join(',') } : {};
                const candidacyResponse = await axios.get(`${this.apiBaseUrl}/api/analysis/candidacy`, { params });
                this.updateSummaryCards(candidacyResponse.data, 'candidacy');
                this.renderCharts(candidacyResponse.data, 'candidacy');
            } catch (error) {
                console.log('Candidacy data not available');
            }

        } catch (error) {
            console.error('Error loading analysis data:', error);
            this.showNotification('分析データの読み込みに失敗しました', 'error');
        }
    }

    // Update summary cards
    updateSummaryCards(analysisData, type) {
        const summaryCards = document.getElementById('summary-cards');
        
        if (type === 'candidacy' && analysisData.summary) {
            const summary = analysisData.summary;
            summaryCards.innerHTML = `
                <div class="summary-card">
                    <h4>総応募数</h4>
                    <div class="value">${summary.total_applications?.toLocaleString() || 'N/A'}</div>
                    <div class="subtitle">候補者データ</div>
                </div>
                <div class="summary-card">
                    <h4>データ項目数</h4>
                    <div class="value">${summary.data_columns?.length || 'N/A'}</div>
                    <div class="subtitle">分析項目</div>
                </div>
                <div class="summary-card">
                    <h4>期間</h4>
                    <div class="value">${analysisData.timeline?.date_range?.total_days || 'N/A'}</div>
                    <div class="subtitle">日数</div>
                </div>
                <div class="summary-card">
                    <h4>チャネル数</h4>
                    <div class="value">${analysisData.application_channels?.total_channels || 'N/A'}</div>
                    <div class="subtitle">応募経路</div>
                </div>
            `;
        }
    }

    // Render charts
    async renderCharts(analysisData, type) {
        if (type === 'candidacy') {
            await this.renderApplicationChannelsChart();
            await this.renderTimelineChart();
            await this.renderDemographicsCharts();
        }
    }

    // Render application channels pie chart
    async renderApplicationChannelsChart() {
        try {
            const params = this.selectedJobPositions.length > 0 ? { job_positions: this.selectedJobPositions.join(',') } : {};
            const response = await axios.get(`${this.apiBaseUrl}/api/charts/application-channels`, { params });
            const chartData = response.data.data;

            if (!chartData || chartData.length === 0) {
                document.getElementById('application-channels-chart').innerHTML = 
                    '<div style="text-align: center; padding: 50px; color: #666;">候補者データをアップロードしてください</div>';
                return;
            }

            const data = [{
                values: chartData.map(d => d.value),
                labels: chartData.map(d => d.name),
                type: 'pie',
                hovertemplate: '%{label}<br>%{value}%<br><extra></extra>',
                textinfo: 'label+percent'
            }];

            const layout = {
                title: response.data.title,
                showlegend: true,
                height: 300,
                margin: { t: 50, b: 20, l: 20, r: 20 },
                font: { family: 'Segoe UI, sans-serif' }
            };

            Plotly.newPlot('application-channels-chart', data, layout, {responsive: true});
            
            // Clear any loading message
            const loadingMsg = document.querySelector('#application-channels-chart div[style*="データを読み込み中"]');
            if (loadingMsg) loadingMsg.remove();
        } catch (error) {
            console.error('Error rendering application channels chart:', error);
            document.getElementById('application-channels-chart').innerHTML = 
                '<div style="text-align: center; padding: 50px; color: #e74c3c;">グラフの読み込みに失敗しました</div>';
        }
    }

    // Render timeline chart
    async renderTimelineChart() {
        try {
            const params = this.selectedJobPositions.length > 0 ? { job_positions: this.selectedJobPositions.join(',') } : {};
            const response = await axios.get(`${this.apiBaseUrl}/api/charts/timeline`, { params });
            const chartData = response.data.data;

            if (!chartData || chartData.length === 0) {
                document.getElementById('timeline-chart').innerHTML = 
                    '<div style="text-align: center; padding: 50px; color: #666;">候補者データをアップロードしてください</div>';
                return;
            }

            const data = [{
                x: chartData.map(d => d.month),
                y: chartData.map(d => d.applications),
                type: 'scatter',
                mode: 'lines+markers',
                line: { color: '#3498db', width: 3 },
                marker: { color: '#3498db', size: 8 }
            }];

            const layout = {
                title: response.data.title,
                xaxis: { title: '月' },
                yaxis: { title: '応募数' },
                height: 300,
                margin: { t: 50, b: 50, l: 60, r: 20 },
                font: { family: 'Segoe UI, sans-serif' }
            };

            Plotly.newPlot('timeline-chart', data, layout, {responsive: true});
        } catch (error) {
            console.error('Error rendering timeline chart:', error);
            document.getElementById('timeline-chart').innerHTML = 
                '<div style="text-align: center; padding: 50px; color: #e74c3c;">グラフの読み込みに失敗しました</div>';
        }
    }

    // Render demographics charts
    async renderDemographicsCharts() {
        try {
            const params = this.selectedJobPositions.length > 0 ? { job_positions: this.selectedJobPositions.join(',') } : {};
            const response = await axios.get(`${this.apiBaseUrl}/api/charts/demographics`, { params });
            const charts = response.data;

            // Age distribution chart
            if (charts.age_distribution && charts.age_distribution.data && charts.age_distribution.data.length > 0) {
                const chartData = charts.age_distribution.data;
                const data = [{
                    x: chartData.map(d => d.group),
                    y: chartData.map(d => d.count),
                    type: 'bar',
                    marker: { color: '#e74c3c' }
                }];

                const layout = {
                    title: charts.age_distribution.title,
                    xaxis: { title: '年齢グループ' },
                    yaxis: { title: '人数' },
                    height: 300,
                    margin: { t: 50, b: 50, l: 50, r: 20 },
                    font: { family: 'Segoe UI, sans-serif' }
                };

                Plotly.newPlot('age-distribution-chart', data, layout, {responsive: true});
            } else {
                document.getElementById('age-distribution-chart').innerHTML = 
                    '<div style="text-align: center; padding: 50px; color: #666;">候補者データをアップロードしてください</div>';
            }

            // Education distribution chart
            if (charts.education_distribution && charts.education_distribution.data && charts.education_distribution.data.length > 0) {
                const chartData = charts.education_distribution.data;
                const data = [{
                    x: chartData.map(d => d.count),
                    y: chartData.map(d => d.education),
                    type: 'bar',
                    orientation: 'h',
                    marker: { color: '#27ae60' }
                }];

                const layout = {
                    title: charts.education_distribution.title,
                    xaxis: { title: '人数' },
                    yaxis: { title: '学歴' },
                    height: 300,
                    margin: { t: 50, b: 50, l: 200, r: 20 },
                    font: { family: 'Segoe UI, sans-serif' }
                };

                Plotly.newPlot('education-distribution-chart', data, layout, {responsive: true});
            } else {
                document.getElementById('education-distribution-chart').innerHTML = 
                    '<div style="text-align: center; padding: 50px; color: #666;">候補者データをアップロードしてください</div>';
            }
        } catch (error) {
            console.error('Error rendering demographics charts:', error);
            document.getElementById('age-distribution-chart').innerHTML = 
                '<div style="text-align: center; padding: 50px; color: #e74c3c;">グラフの読み込みに失敗しました</div>';
            document.getElementById('education-distribution-chart').innerHTML = 
                '<div style="text-align: center; padding: 50px; color: #e74c3c;">グラフの読み込みに失敗しました</div>';
        }
    }


    // Switch tabs
    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.style.display = 'none';
        });
        document.getElementById(`${tabName}-tab`).style.display = 'block';

        // Initialize keyword tab if selected
        if (tabName === 'keyword' && this.interviewerData) {
            this.initializeKeywordAnalysisTab();
        }
    }

    // Show notification toast
    showNotification(message, type = 'info') {
        const toast = document.getElementById('notification-toast');
        toast.textContent = message;
        toast.className = `notification-toast ${type} show`;

        setTimeout(() => {
            toast.classList.remove('show');
        }, 5000);
    }

    // Auto-load existing data from src directory
    async autoLoadExistingData() {
        try {
            this.showNotification('既存データを自動読み込み中...', 'info');
            
            // Try to load existing data via API
            const response = await axios.post(`${this.apiBaseUrl}/api/auto-load-data`, {});
            
            if (response.data.candidacy_loaded || response.data.evaluation_loaded) {
                this.showDashboard();
                
                // Wait a bit for dashboard to be visible, then load analysis
                setTimeout(() => {
                    this.loadAnalysisData();
                }, 500);
                
                // Try to load interviewer data
                setTimeout(() => {
                    this.loadInterviewerData();
                }, 1000);
                
                let message = '自動読み込み完了: ';
                if (response.data.candidacy_loaded) message += `候補者データ(${response.data.candidacy_records}件) `;
                if (response.data.evaluation_loaded) message += `評価データ(${response.data.evaluation_records}件) `;
                
                this.showNotification(message, 'success');
            } else {
                this.showNotification('手動でデータをアップロードしてください', 'info');
                // Show placeholder messages
                const chartIds = ['application-channels-chart', 'timeline-chart', 'age-distribution-chart', 'education-distribution-chart'];
                chartIds.forEach(id => {
                    document.getElementById(id).innerHTML = 
                        '<div style="text-align: center; padding: 50px; color: #666;">データをアップロードしてください</div>';
                });
            }
        } catch (error) {
            console.error('Auto-load failed:', error);
            this.showNotification('手動でデータをアップロードしてください', 'info');
            // Show placeholder messages
            const chartIds = ['application-channels-chart', 'timeline-chart', 'age-distribution-chart', 'education-distribution-chart'];
            chartIds.forEach(id => {
                document.getElementById(id).innerHTML = 
                    '<div style="text-align: center; padding: 50px; color: #666;">データをアップロードしてください</div>';
            });
        }
    }

    // Interviewer Analysis Methods
    async loadInterviewerData() {
        try {
            document.getElementById('interviewer-loading').style.display = 'block';
            document.getElementById('interviewer-no-data').style.display = 'none';
            document.getElementById('interviewer-dashboard').style.display = 'none';

            const response = await axios.post(`${this.apiBaseUrl}/api/load-interviewer-data`);
            
            if (response.data.success) {
                this.interviewerData = response.data.data;
                this.displayInterviewerSummary(response.data.summary);
                this.displayInterviewerList();
                
                document.getElementById('interviewer-loading').style.display = 'none';
                document.getElementById('interviewer-dashboard').style.display = 'block';
                this.showNotification('面接官データを読み込みました', 'success');
            } else {
                throw new Error('Failed to load interviewer data');
            }
        } catch (error) {
            console.error('Error loading interviewer data:', error);
            document.getElementById('interviewer-loading').style.display = 'none';
            document.getElementById('interviewer-no-data').style.display = 'block';
            this.showNotification('面接官データの読み込みに失敗しました', 'error');
        }
    }

    displayInterviewerSummary(summary) {
        const statsElement = document.getElementById('stats-summary');
        statsElement.textContent = `${summary.total_interviewers}名の面接官、${summary.total_responses}件の回答`;
    }

    displayInterviewerList() {
        const listElement = document.getElementById('interviewer-list');
        const interviewers = this.getUniqueInterviewers();
        
        listElement.innerHTML = '';
        
        interviewers.forEach(interviewer => {
            const card = document.createElement('div');
            card.className = 'interviewer-card';
            card.innerHTML = `
                <h5>${interviewer.name}</h5>
                <p>回答数: ${interviewer.count}件</p>
                <p>評価候補者: ${interviewer.candidates}名</p>
            `;
            card.onclick = () => this.showInterviewerDetail(interviewer.name);
            listElement.appendChild(card);
        });
    }

    getUniqueInterviewers() {
        if (!this.interviewerData) return [];
        
        const interviewerMap = {};
        
        this.interviewerData.forEach(row => {
            const name = row['評価者名'];
            if (!interviewerMap[name]) {
                interviewerMap[name] = {
                    name: name,
                    count: 0,
                    candidates: new Set()
                };
            }
            interviewerMap[name].count++;
            interviewerMap[name].candidates.add(row['応募者名']);
        });
        
        return Object.values(interviewerMap).map(interviewer => ({
            ...interviewer,
            candidates: interviewer.candidates.size
        })).sort((a, b) => b.count - a.count);
    }

    showInterviewerDetail(interviewerName) {
        this.currentInterviewer = interviewerName;
        document.getElementById('interviewer-list-section').style.display = 'none';
        document.getElementById('interviewer-detail-section').style.display = 'block';
        document.getElementById('interviewer-detail-title').textContent = `${interviewerName} の評価詳細`;
        
        const evaluations = this.interviewerData.filter(row => row['評価者名'] === interviewerName);
        this.displayEvaluationDetails(evaluations);
    }

    displayEvaluationDetails(evaluations) {
        const container = document.getElementById('interviewer-evaluations');
        container.innerHTML = '';
        
        evaluations.forEach(evaluation => {
            const card = document.createElement('div');
            card.className = 'evaluation-card';
            card.innerHTML = `
                <div class="evaluation-header">
                    <h6>${evaluation['応募者名']}</h6>
                    <span class="evaluation-date">${evaluation['投稿日時']}</span>
                </div>
                <div class="evaluation-content">
                    <p><strong>${evaluation['項目名']}:</strong></p>
                    <p>${evaluation['回答'] || '回答なし'}</p>
                </div>
            `;
            container.appendChild(card);
        });
    }

    showInterviewerList() {
        document.getElementById('interviewer-detail-section').style.display = 'none';
        document.getElementById('interviewer-list-section').style.display = 'block';
    }

    filterInterviewers() {
        const searchTerm = document.getElementById('interviewer-search').value.toLowerCase();
        const cards = document.querySelectorAll('.interviewer-card');
        
        cards.forEach(card => {
            const name = card.querySelector('h5').textContent.toLowerCase();
            card.style.display = name.includes(searchTerm) ? 'block' : 'none';
        });
    }

    // Keyword Analysis Methods
    async initializeKeywordAnalysisTab() {
        try {
            document.getElementById('keyword-loading').style.display = 'block';
            document.getElementById('keyword-dashboard').style.display = 'none';
            document.getElementById('keyword-no-data').style.display = 'none';

            // Populate interviewer dropdown
            this.populateInterviewerSelector();
            
            document.getElementById('keyword-loading').style.display = 'none';
            document.getElementById('keyword-dashboard').style.display = 'block';
            
            this.showNotification('キーワード分析タブを初期化しました', 'info');
        } catch (error) {
            console.error('Error initializing keyword analysis:', error);
            document.getElementById('keyword-loading').style.display = 'none';
            document.getElementById('keyword-no-data').style.display = 'block';
            this.showNotification('キーワード分析の初期化に失敗しました', 'error');
        }
    }

    populateInterviewerSelector() {
        const selector = document.getElementById('keyword-interviewer-select');
        selector.innerHTML = '<option value="">面接官を選択してください</option>';
        
        if (!this.interviewerData) return;

        // Get unique interviewers
        const interviewers = [...new Set(this.interviewerData.map(row => row['評価者名']))];
        
        interviewers.forEach(interviewer => {
            const option = document.createElement('option');
            option.value = interviewer;
            option.textContent = interviewer;
            selector.appendChild(option);
        });

        // Update summary
        document.getElementById('analyzed-interviewers').textContent = interviewers.length;
    }

    async analyzeSelectedInterviewerKeywords() {
        const selectedInterviewer = document.getElementById('keyword-interviewer-select').value;
        
        if (!selectedInterviewer) {
            this.showNotification('面接官を選択してください', 'warning');
            return;
        }

        try {
            this.showLoading(true);
            
            // Get keyword analysis for selected interviewer
            const response = await axios.get(`${this.apiBaseUrl}/api/analysis/keywords/${encodeURIComponent(selectedInterviewer)}`);
            
            if (response.data.success) {
                await this.displayKeywordAnalysis(selectedInterviewer, response.data.data);
                document.getElementById('keyword-results').style.display = 'block';
                this.showNotification(`${selectedInterviewer}のキーワード分析が完了しました`, 'success');
            } else {
                throw new Error('キーワード分析に失敗しました');
            }
        } catch (error) {
            console.error('Error analyzing keywords:', error);
            this.showNotification('キーワード分析に失敗しました', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    async displayKeywordAnalysis(interviewerName, analysisData) {
        try {
            // Display top keywords
            this.displayTopKeywords(analysisData.top_keywords || []);
            
            // Display distinctive keywords (TF-IDF)
            this.displayDistinctiveKeywords(analysisData.distinctive_keywords || []);
            
            // Display category analysis chart
            this.displayCategoryChart(analysisData.category_scores || {});
            
            // Generate word cloud
            await this.generateWordCloud(interviewerName);
            
        } catch (error) {
            console.error('Error displaying keyword analysis:', error);
            this.showNotification('分析結果の表示に失敗しました', 'error');
        }
    }

    displayTopKeywords(topKeywords) {
        const container = document.getElementById('top-keywords-list');
        container.innerHTML = '';
        
        topKeywords.slice(0, 10).forEach((item, index) => {
            const [keyword, count] = item;
            const keywordElement = document.createElement('div');
            keywordElement.className = 'keyword-item';
            keywordElement.innerHTML = `
                <span class="keyword-rank">${index + 1}</span>
                <span class="keyword-text">${keyword}</span>
                <span class="keyword-count">${count}回</span>
            `;
            container.appendChild(keywordElement);
        });
    }

    displayDistinctiveKeywords(distinctiveKeywords) {
        const container = document.getElementById('distinctive-keywords-list');
        container.innerHTML = '';
        
        distinctiveKeywords.slice(0, 10).forEach((item, index) => {
            const [keyword, score] = item;
            const keywordElement = document.createElement('div');
            keywordElement.className = 'keyword-item distinctive';
            keywordElement.innerHTML = `
                <span class="keyword-rank">${index + 1}</span>
                <span class="keyword-text">${keyword}</span>
                <span class="keyword-score">${score.toFixed(3)}</span>
            `;
            container.appendChild(keywordElement);
        });
    }

    displayCategoryChart(categoryScores) {
        const categories = Object.keys(categoryScores);
        const scores = Object.values(categoryScores);
        
        if (categories.length === 0) {
            document.getElementById('category-chart').innerHTML = 
                '<p class="no-data">カテゴリデータがありません</p>';
            return;
        }

        const categoryLabels = {
            'technical': '技術力',
            'communication': 'コミュニケーション',
            'leadership': 'リーダーシップ',
            'attitude': '積極性・態度',
            'problem_solving': '問題解決力',
            'personality': '人格・人柄'
        };

        const data = [{
            type: 'bar',
            x: categories.map(cat => categoryLabels[cat] || cat),
            y: scores,
            marker: { color: '#3498db' }
        }];

        const layout = {
            title: '評価観点の重要度',
            xaxis: { title: '評価観点' },
            yaxis: { title: '重要度スコア' },
            margin: { t: 40, b: 40, l: 60, r: 20 },
            height: 300
        };

        Plotly.newPlot('category-chart', data, layout, {responsive: true});
    }

    async generateWordCloud(interviewerName) {
        try {
            const response = await axios.get(`${this.apiBaseUrl}/api/analysis/keywords/wordcloud/${encodeURIComponent(interviewerName)}`);
            
            if (response.data.success) {
                this.displayWordCloud(response.data.wordcloud_data);
            }
        } catch (error) {
            console.error('Error generating word cloud:', error);
            document.getElementById('keyword-wordcloud').innerHTML = 
                '<p class="error">ワードクラウドの生成に失敗しました</p>';
        }
    }

    displayWordCloud(wordcloudData) {
        const container = document.getElementById('keyword-wordcloud');
        container.innerHTML = '';
        
        if (!wordcloudData || wordcloudData.length === 0) {
            container.innerHTML = '<p class="no-data">キーワードが見つかりませんでした</p>';
            return;
        }

        // Simple word cloud using HTML/CSS
        const cloudContainer = document.createElement('div');
        cloudContainer.className = 'simple-wordcloud';
        
        wordcloudData.slice(0, 30).forEach(item => {
            const wordElement = document.createElement('span');
            wordElement.className = 'word-item';
            wordElement.textContent = item.text;
            
            // Size based on frequency
            const fontSize = Math.max(12, Math.min(24, 12 + (item.value * 2)));
            wordElement.style.fontSize = `${fontSize}px`;
            
            cloudContainer.appendChild(wordElement);
        });
        
        container.appendChild(cloudContainer);
    }

    async showKeywordComparison() {
        try {
            this.showLoading(true);
            
            const response = await axios.get(`${this.apiBaseUrl}/api/analysis/keywords/comparison`);
            
            if (response.data.success) {
                this.displayComparisonChart(response.data.comparison_data);
                document.getElementById('keyword-comparison').style.display = 'block';
                this.showNotification('比較分析を表示しました', 'success');
            }
        } catch (error) {
            console.error('Error loading comparison data:', error);
            this.showNotification('比較分析の読み込みに失敗しました', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    displayComparisonChart(comparisonData) {
        if (!comparisonData.category_comparison) {
            document.getElementById('comparison-chart').innerHTML = 
                '<p class="no-data">比較データがありません</p>';
            return;
        }

        const { interviewers, categories, scores } = comparisonData.category_comparison;
        
        const categoryLabels = {
            'technical': '技術力',
            'communication': 'コミュニケーション',
            'leadership': 'リーダーシップ',
            'attitude': '積極性・態度',
            'problem_solving': '問題解決力',
            'personality': '人格・人柄'
        };

        const data = categories.map((category, categoryIndex) => ({
            type: 'bar',
            name: categoryLabels[category] || category,
            x: interviewers,
            y: scores.map(row => row[categoryIndex])
        }));

        const layout = {
            title: '面接官別評価観点比較',
            xaxis: { title: '面接官' },
            yaxis: { title: '重要度スコア' },
            barmode: 'group',
            margin: { t: 40, b: 100, l: 60, r: 20 },
            height: 400
        };

        Plotly.newPlot('comparison-chart', data, layout, {responsive: true});
    }

    // Precompute keyword analysis for all interviewers
    async precomputeKeywordAnalysis() {
        try {
            const statusElement = document.getElementById('precompute-status');
            statusElement.textContent = '分析を実行中...';
            statusElement.style.color = '#f39c12';
            
            this.showLoading(true);
            
            const response = await axios.post(`${this.apiBaseUrl}/api/analysis/keywords/precompute`);
            
            if (response.data.success) {
                const message = `完了: ${response.data.interviewers_analyzed}名の面接官`;
                statusElement.textContent = message;
                statusElement.style.color = '#27ae60';
                this.showNotification(response.data.message, 'success');
                
                // Clear status after 5 seconds
                setTimeout(() => {
                    statusElement.textContent = '';
                }, 5000);
            } else {
                throw new Error('事前計算に失敗しました');
            }
        } catch (error) {
            console.error('Error in precompute:', error);
            const statusElement = document.getElementById('precompute-status');
            statusElement.textContent = 'エラーが発生しました';
            statusElement.style.color = '#e74c3c';
            this.showNotification('事前計算に失敗しました', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    // Load job positions from API and populate multiselect
    async loadJobPositions() {
        try {
            const response = await axios.get(`${this.apiBaseUrl}/api/job-positions`);
            const jobPositions = response.data.job_positions;
            
            const optionsContainer = document.getElementById('multiselect-options');
            if (optionsContainer) {
                // Clear existing options
                optionsContainer.innerHTML = '';
                
                // Add job position options (exclude "全て" since we handle it differently)
                jobPositions.forEach(position => {
                    if (position !== '全て') {
                        const optionDiv = document.createElement('div');
                        optionDiv.className = 'multiselect-option';
                        optionDiv.innerHTML = `
                            <input type="checkbox" id="job-${position}" value="${position}" onchange="window.dashboardInstance.onJobPositionToggle('${position}')">
                            <label for="job-${position}" onclick="window.dashboardInstance.toggleJobPosition('${position}')">${position}</label>
                        `;
                        optionsContainer.appendChild(optionDiv);
                    }
                });
                
                console.log(`Loaded ${jobPositions.length - 1} job positions`);
                this.jobPositions = jobPositions.filter(pos => pos !== '全て');
            }
        } catch (error) {
            console.log('Job positions not available yet');
        }
    }

    // Toggle multiselect dropdown visibility
    toggleMultiselect() {
        const dropdown = document.getElementById('multiselect-dropdown');
        const display = document.getElementById('multiselect-display');
        
        dropdown.classList.toggle('active');
        display.classList.toggle('active');
    }

    // Handle individual job position toggle
    onJobPositionToggle(position) {
        const checkbox = document.getElementById(`job-${position}`);
        if (checkbox.checked) {
            if (!this.selectedJobPositions.includes(position)) {
                this.selectedJobPositions.push(position);
            }
        } else {
            this.selectedJobPositions = this.selectedJobPositions.filter(pos => pos !== position);
        }
        
        this.updateSelectedDisplay();
        this.reloadDashboardData();
    }

    // Toggle job position programmatically (when clicking label)
    toggleJobPosition(position) {
        const checkbox = document.getElementById(`job-${position}`);
        checkbox.checked = !checkbox.checked;
        this.onJobPositionToggle(position);
    }

    // Select all job positions
    selectAllPositions() {
        this.selectedJobPositions = [...this.jobPositions];
        this.updateCheckboxes();
        this.updateSelectedDisplay();
        this.reloadDashboardData();
    }

    // Clear all selections
    clearAllPositions() {
        this.selectedJobPositions = [];
        this.updateCheckboxes();
        this.updateSelectedDisplay();
        this.reloadDashboardData();
    }

    // Update checkbox states
    updateCheckboxes() {
        this.jobPositions.forEach(position => {
            const checkbox = document.getElementById(`job-${position}`);
            if (checkbox) {
                checkbox.checked = this.selectedJobPositions.includes(position);
            }
        });
    }

    // Update selected display text
    updateSelectedDisplay() {
        const selectedText = document.querySelector('.selected-text');
        const filteredCount = document.getElementById('filtered-count');
        
        if (this.selectedJobPositions.length === 0) {
            selectedText.textContent = '全て選択';
            filteredCount.textContent = '全データ表示中';
            filteredCount.className = 'filter-count';
        } else if (this.selectedJobPositions.length === 1) {
            selectedText.textContent = this.selectedJobPositions[0];
            filteredCount.textContent = `${this.selectedJobPositions[0]} でフィルタ中`;
            filteredCount.className = 'filter-count filtered';
        } else {
            selectedText.textContent = `${this.selectedJobPositions.length}個の職種を選択`;
            filteredCount.textContent = `${this.selectedJobPositions.length}個の職種でフィルタ中`;
            filteredCount.className = 'filter-count filtered';
        }
    }

    // Filter job position list based on search
    filterJobPositions() {
        const searchTerm = document.getElementById('job-search').value.toLowerCase();
        const options = document.querySelectorAll('.multiselect-option');
        
        options.forEach(option => {
            const label = option.querySelector('label').textContent.toLowerCase();
            if (label.includes(searchTerm)) {
                option.classList.remove('hidden');
            } else {
                option.classList.add('hidden');
            }
        });
    }

    // Reload dashboard data with current filters
    async reloadDashboardData() {
        this.showLoading(true);
        try {
            await this.loadAnalysisData();
        } catch (error) {
            console.error('Error reloading data:', error);
            this.showNotification('データの再読み込みに失敗しました', 'error');
        } finally {
            this.showLoading(false);
        }
    }

    // Setup click outside handler to close multiselect
    setupMultiselectCloseHandler() {
        document.addEventListener('click', (event) => {
            const multiselectContainer = event.target.closest('.multiselect-container');
            const dropdown = document.getElementById('multiselect-dropdown');
            const display = document.getElementById('multiselect-display');
            
            if (!multiselectContainer && dropdown.classList.contains('active')) {
                dropdown.classList.remove('active');
                display.classList.remove('active');
            }
        });
    }
}

// Initialize the dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const dashboard = new HRAnalyticsDashboard();
    window.dashboardInstance = dashboard;
    
    // Initialize empty chart placeholders
    const chartIds = ['application-channels-chart', 'timeline-chart', 'age-distribution-chart', 'education-distribution-chart'];
    chartIds.forEach(id => {
        document.getElementById(id).innerHTML = 
            '<div style="text-align: center; padding: 50px; color: #666;">データを読み込み中...</div>';
    });
    
    // Auto-load existing data from src directory
    setTimeout(() => {
        dashboard.autoLoadExistingData();
    }, 2000);
});

// Make functions available globally 
window.loadAnalysisData = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.loadAnalysisData();
    } else {
        const dashboard = new HRAnalyticsDashboard();
        dashboard.loadAnalysisData();
    }
};

window.toggleMultiselect = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.toggleMultiselect();
    }
};

window.selectAll = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.selectAllPositions();
    }
};

window.clearAll = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.clearAllPositions();
    }
};

window.filterJobPositions = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.filterJobPositions();
    }
};

window.filterInterviewers = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.filterInterviewers();
    }
};

window.showInterviewerList = function() {
    if (window.dashboardInstance) {
        window.dashboardInstance.showInterviewerList();
    }
};