// Enhanced Smart Retail JavaScript with Robust Voice Recognition
class SmartRetailApp {
    constructor() {
        this.currentSection = 'dashboard';
        this.cart = [];
        this.products = [];
        this.transactions = [];
        this.voiceRecognition = null;
        this.isListening = false;
        this.charts = {};
        this.lastVoiceCommand = '';
        this.voiceCommands = {
            navigation: ['dashboard', 'products', 'sales', 'transactions', 'analytics', 'predictions', 'inventory'],
            actions: ['search', 'find', 'add', 'remove', 'show', 'open', 'help'],
            products: [] // Will be populated with product names
        };
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.initializeVoiceRecognition();
        this.loadDashboardData();
        this.setupThemeToggle();
        this.initializeCharts();
        this.loadTransactions();
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-item').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = e.currentTarget.getAttribute('href').substring(1);
                this.navigateToSection(section);
            });
        });

        // Voice search button
        document.getElementById('voiceSearchBtn').addEventListener('click', () => {
            this.toggleVoiceRecognition();
        });

        // Global search with enhanced functionality
        const globalSearch = document.getElementById('globalSearch');
        globalSearch.addEventListener('input', (e) => {
            this.handleGlobalSearch(e.target.value);
        });

        globalSearch.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.executeSearch(e.target.value);
            }
        });

        // Date range change
        document.getElementById('dateRange').addEventListener('change', (e) => {
            this.loadDashboardData(e.target.value);
        });

        // Refresh data
        document.getElementById('refreshData').addEventListener('click', () => {
            this.refreshAllData();
        });

        // Sales prediction form
        const salesForm = document.getElementById('salesPredictionForm');
        if (salesForm) {
            salesForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleSalesPrediction(e.target);
            });
        }

        // Stock prediction form
        const stockForm = document.getElementById('stockPredictionForm');
        if (stockForm) {
            stockForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleStockPrediction(e.target);
            });
        }

        // Add product button
        const addProductBtn = document.getElementById('addProductBtn');
        if (addProductBtn) {
            addProductBtn.addEventListener('click', () => {
                this.showAddProductModal();
            });
        }

        // Process sale button
        const processSaleBtn = document.getElementById('processSaleBtn');
        if (processSaleBtn) {
            processSaleBtn.addEventListener('click', () => {
                this.processSale();
            });
        }

        // Product search in sales
        const productSearch = document.getElementById('productSearch');
        if (productSearch) {
            productSearch.addEventListener('input', (e) => {
                this.searchProductsForSale(e.target.value);
            });
        }

        // Profile dropdown
        const profileBtn = document.getElementById('profileBtn');
        const profileDropdown = document.getElementById('profileDropdown');
        if (profileBtn && profileDropdown) {
            profileBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                profileDropdown.classList.toggle('hidden');
            });

            document.addEventListener('click', () => {
                profileDropdown.classList.add('hidden');
            });
        }

        // Transaction filters
        const transactionDateFilter = document.getElementById('transactionDateFilter');
        const paymentMethodFilter = document.getElementById('paymentMethodFilter');
        
        if (transactionDateFilter) {
            transactionDateFilter.addEventListener('change', () => {
                this.filterTransactions();
            });
        }

        if (paymentMethodFilter) {
            paymentMethodFilter.addEventListener('change', () => {
                this.filterTransactions();
            });
        }

        // Receipt modal
        const closeReceiptModal = document.getElementById('closeReceiptModal');
        if (closeReceiptModal) {
            closeReceiptModal.addEventListener('click', () => {
                document.getElementById('receiptModal').classList.add('hidden');
            });
        }

        const printReceipt = document.getElementById('printReceipt');
        if (printReceipt) {
            printReceipt.addEventListener('click', () => {
                this.printReceipt();
            });
        }
    }

    navigateToSection(section) {
        // Hide all sections
        document.querySelectorAll('[id$="-section"]').forEach(sec => {
            sec.classList.add('hidden');
        });

        // Show selected section
        const targetSection = document.getElementById(`${section}-section`);
        if (targetSection) {
            targetSection.classList.remove('hidden');
        }

        // Update navigation
        document.querySelectorAll('.nav-item').forEach(link => {
            link.classList.remove('active');
        });
        const activeNav = document.querySelector(`[href="#${section}"]`);
        if (activeNav) {
            activeNav.classList.add('active');
        }

        this.currentSection = section;

        // Load section-specific data
        switch(section) {
            case 'products':
                this.loadProducts();
                break;
            case 'sales':
                this.loadSalesData();
                break;
            case 'transactions':
                this.loadTransactions();
                break;
            case 'analytics':
                this.loadAnalytics();
                break;
            case 'predictions':
                this.loadPredictionData();
                break;
        }
    }

    // Enhanced Voice Recognition
    initializeVoiceRecognition() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.voiceRecognition = new SpeechRecognition();
            
            // Enhanced configuration for better recognition
            this.voiceRecognition.continuous = false;
            this.voiceRecognition.interimResults = true;
            this.voiceRecognition.lang = 'en-US';
            this.voiceRecognition.maxAlternatives = 5; // Increased for better options
            this.voiceRecognition.serviceURI = ''; // Use default service
            
            // Add alternative languages for better recognition
            const alternativeLanguages = ['en-GB', 'en-AU', 'en-CA'];
            
            this.voiceRecognition.onstart = () => {
                this.isListening = true;
                this.updateVoiceUI(true);
                this.showVoiceFeedback('🎤 Listening... Speak clearly!', 'listening');
            };
    
            this.voiceRecognition.onresult = (event) => {
                let interimTranscript = '';
                let finalTranscript = '';
                let alternatives = [];
    
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    const result = event.results[i];
                    
                    // Collect alternatives for better matching
                    for (let j = 0; j < result.length; j++) {
                        alternatives.push(result[j].transcript.toLowerCase().trim());
                    }
                    
                    if (result.isFinal) {
                        finalTranscript += result[0].transcript;
                    } else {
                        interimTranscript += result[0].transcript;
                    }
                }
    
                // Show interim results
                if (interimTranscript) {
                    this.showVoiceFeedback(`🔍 Hearing: "${interimTranscript}"`, 'processing');
                }
    
                // Process final results with alternatives
                if (finalTranscript) {
                    this.lastVoiceCommand = finalTranscript.toLowerCase().trim();
                    this.showVoiceFeedback(`✅ Command: "${finalTranscript}"`, 'command');
                    
                    // Try the main command first
                    let commandProcessed = this.processVoiceCommand(this.lastVoiceCommand);
                    
                    // If not processed, try alternatives
                    if (!commandProcessed && alternatives.length > 1) {
                        for (let i = 1; i < Math.min(alternatives.length, 3); i++) {
                            const altCommand = this.cleanVoiceInput(alternatives[i]);
                            if (altCommand !== this.lastVoiceCommand) {
                                this.showVoiceFeedback(`🔄 Trying alternative: "${altCommand}"`, 'processing');
                                commandProcessed = this.processVoiceCommand(altCommand);
                                if (commandProcessed) break;
                            }
                        }
                    }
                    
                    if (!commandProcessed) {
                        this.handleUnrecognizedCommand(finalTranscript, alternatives);
                    }
                }
            };
    
            // Rest of the voice recognition setup remains the same...
            this.voiceRecognition.onerror = (event) => {
                console.error('Voice recognition error:', event.error);
                let errorMessage = 'Voice recognition error';
                
                switch(event.error) {
                    case 'no-speech':
                        errorMessage = 'No speech detected. Please try again and speak clearly.';
                        break;
                    case 'audio-capture':
                        errorMessage = 'Microphone not available. Check permissions.';
                        break;
                    case 'not-allowed':
                        errorMessage = 'Microphone access denied. Please allow access.';
                        break;
                    case 'network':
                        errorMessage = 'Network error. Check your connection.';
                        break;
                    default:
                        errorMessage = `Voice error: ${event.error}`;
                }
                
                this.showNotification(errorMessage, 'error');
                this.updateVoiceUI(false);
                this.isListening = false;
            };
    
            this.voiceRecognition.onend = () => {
                this.isListening = false;
                this.updateVoiceUI(false);
                this.hideVoiceFeedback();
            };
        } else {
            this.showNotification('Voice recognition not supported in this browser', 'warning');
        }
    }
    
    toggleVoiceRecognition() {
        if (!this.voiceRecognition) {
            this.showNotification('Voice recognition not available', 'error');
            return;
        }

        if (this.isListening) {
            this.voiceRecognition.stop();
            this.showNotification('Voice recognition stopped', 'info');
        } else {
            try {
                this.voiceRecognition.start();
                this.showNotification('Voice recognition started - speak now!', 'success');
            } catch (error) {
                this.showNotification('Failed to start voice recognition', 'error');
            }
        }
    }
    handleUnrecognizedCommand(originalCommand, alternatives) {
        // Try to find the best product match from all alternatives
        let bestMatch = null;
        let bestScore = 0;
        
        const allCommands = [originalCommand, ...alternatives].map(cmd => this.cleanVoiceInput(cmd));
        
        for (const command of allCommands) {
            const searchResults = this.advancedProductSearch(command);
            if (searchResults.length > 0 && searchResults[0].searchScore > bestScore) {
                bestMatch = searchResults[0];
                bestScore = searchResults[0].searchScore;
            }
        }
        
        if (bestMatch && bestScore > 30) {
            this.showNotification(`🎯 Found similar: "${bestMatch.name}" (${Math.round(bestScore)}% match)`, 'success');
            this.executeAdvancedSearch(bestMatch.name);
        } else {
            // Show helpful suggestions
            const suggestions = this.getVoiceSearchSuggestions();
            this.showNotification(
                `❓ Command not recognized: "${originalCommand}"\n\n💡 Try saying:\n${suggestions}`, 
                'warning', 
                8000
            );
        }
    }
    
    getVoiceSearchSuggestions() {
        const commonProducts = this.products.slice(0, 5).map(p => `"Find ${p.name}"`);
        const suggestions = [
            '"Search for bananas"',
            '"Find milk"',
            '"Show me bread"',
            '"Where is coca cola"',
            ...commonProducts
        ];
        return suggestions.join('\n');
    }
    updateVoiceUI(isActive) {
        const voiceBtn = document.getElementById('voiceSearchBtn');
        const voiceStatus = document.getElementById('voiceStatus');
        
        if (voiceBtn) {
            if (isActive) {
                voiceBtn.classList.add('voice-active');
                voiceBtn.innerHTML = '<i class="fas fa-stop text-white"></i>';
            } else {
                voiceBtn.classList.remove('voice-active');
                voiceBtn.innerHTML = '<i class="fas fa-microphone text-primary"></i>';
            }
        }

        if (voiceStatus) {
            if (isActive) {
                voiceStatus.classList.remove('hidden');
            } else {
                voiceStatus.classList.add('hidden');
            }
        }
    }

    showVoiceFeedback(message, type = 'info') {
        const feedback = document.getElementById('voiceFeedback');
        const commandText = document.getElementById('voiceCommandText');
        
        if (feedback && commandText) {
            commandText.textContent = message;
            feedback.classList.remove('hidden');
        }
    }

    hideVoiceFeedback() {
        const feedback = document.getElementById('voiceFeedback');
        if (feedback) {
            setTimeout(() => {
                feedback.classList.add('hidden');
            }, 2000);
        }
    }

    // Enhanced Voice Command Processing
    processVoiceCommand(command) {
        console.log('Processing voice command:', command);
        
        // Clean and normalize the command
        const normalizedCommand = this.normalizeCommand(command);
        const words = normalizedCommand.split(' ');
        
        // Enhanced pattern matching
        if (this.handleNavigationCommand(normalizedCommand, words)) {
            return;
        }
        
        if (this.handleSearchCommand(normalizedCommand, words)) {
            return;
        }
        
        if (this.handleProductCommand(normalizedCommand, words)) {
            return;
        }
        
        if (this.handlePredictionCommand(normalizedCommand, words)) {
            return;
        }
        
        if (this.handleHelpCommand(normalizedCommand, words)) {
            return;
        }
        
        // If no pattern matches, try fuzzy matching
        this.handleFuzzyCommand(normalizedCommand);
    }

    normalizeCommand(command) {
        return command.toLowerCase()
            .replace(/[^\w\s]/g, '') // Remove punctuation
            .replace(/\s+/g, ' ') // Normalize spaces
            .trim();
    }

    handleNavigationCommand(normalizedCommand, words) {
        const navigationPatterns = [
            { patterns: ['show dashboard', 'go to dashboard', 'open dashboard', 'dashboard'], section: 'dashboard' },
            { patterns: ['show products', 'go to products', 'open products', 'products', 'product list'], section: 'products' },
            { patterns: ['show sales', 'go to sales', 'open sales', 'sales', 'point of sale', 'pos'], section: 'sales' },
            { patterns: ['show transactions', 'go to transactions', 'open transactions', 'transactions', 'bills', 'receipts'], section: 'transactions' },
            { patterns: ['show analytics', 'go to analytics', 'open analytics', 'analytics', 'reports'], section: 'analytics' },
            { patterns: ['show predictions', 'go to predictions', 'open predictions', 'predictions', 'ai predictions', 'machine learning'], section: 'predictions' }
        ];

        for (const nav of navigationPatterns) {
            for (const pattern of nav.patterns) {
                if (normalizedCommand.includes(pattern)) {
                    this.navigateToSection(nav.section);
                    this.showNotification(`Navigated to ${nav.section}`, 'success');
                    return true;
                }
            }
        }
        return false;
    }

    handleSearchCommand(normalizedCommand, words) {
        const searchPatterns = [
            /(?:search for|find|look for|show me|where is|wheres)\s+(.+)/,
            /(.+)\s+(?:product|item|thing)/,
            /(?:i want|i need|get me)\s+(.+)/
        ];
    
        for (const pattern of searchPatterns) {
            const match = normalizedCommand.match(pattern);
            if (match) {
                let searchTerm = match[1].trim();
                
                // Clean up common voice recognition artifacts
                searchTerm = this.cleanVoiceInput(searchTerm);
                
                this.executeAdvancedSearch(searchTerm);
                return true;
            }
        }
    
        // Enhanced direct product search with multiple attempts
        if (words.length <= 4) {
            const searchResults = this.advancedProductSearch(normalizedCommand);
            
            if (searchResults.length > 0) {
                // If we have a very high confidence match, go directly to it
                if (searchResults[0].searchScore > 80) {
                    this.highlightProduct(searchResults[0]);
                    return true;
                }
                
                // Otherwise show all relevant results
                this.executeAdvancedSearch(normalizedCommand);
                return true;
            }
        }
    
        return false;
    }
    
    handleProductCommand(normalizedCommand, words) {
        // Add to cart commands
        const addPatterns = [
            /(?:add|put)\s+(.+)\s+(?:to cart|in cart)/,
            /(?:cart|basket)\s+(.+)/
        ];

        for (const pattern of addPatterns) {
            const match = normalizedCommand.match(pattern);
            if (match) {
                const productName = match[1].trim();
                this.addProductToCartByVoice(productName);
                return true;
            }
        }

        // Remove from cart commands
        const removePatterns = [
            /(?:remove|delete)\s+(.+)\s+(?:from cart|from basket)/
        ];

        for (const pattern of removePatterns) {
            const match = normalizedCommand.match(pattern);
            if (match) {
                const productName = match[1].trim();
                this.removeProductFromCartByVoice(productName);
                return true;
            }
        }

        return false;
    }

    handlePredictionCommand(normalizedCommand, words) {
        if (normalizedCommand.includes('predict sales') || normalizedCommand.includes('sales prediction')) {
            this.navigateToSection('predictions');
            this.showNotification('Opened sales predictions', 'success');
            return true;
        }
        
        if (normalizedCommand.includes('predict stock') || normalizedCommand.includes('stock prediction')) {
            this.navigateToSection('predictions');
            this.showNotification('Opened stock predictions', 'success');
            return true;
        }

        return false;
    }

    handleHelpCommand(normalizedCommand, words) {
        if (normalizedCommand.includes('help') || normalizedCommand.includes('what can you do') || normalizedCommand.includes('commands')) {
            this.showVoiceHelp();
            return true;
        }
        return false;
    }

    handleFuzzyCommand(normalizedCommand) {
        // Try to find closest matching product
        const bestMatch = this.findBestProductMatch(normalizedCommand);
        if (bestMatch) {
            this.showNotification(`Did you mean "${bestMatch.name}"? Adding to search results.`, 'info');
            this.executeAdvancedSearch(bestMatch.name);
        } else {
            this.showNotification(`Command not recognized: "${normalizedCommand}". Say "help" for available commands.`, 'warning');
        }
    }

    // Enhanced Search Functions
    executeAdvancedSearch(searchTerm) {
        if (!searchTerm.trim()) return;

        // Update search input
        const searchInput = document.getElementById('globalSearch');
        if (searchInput) {
            searchInput.value = searchTerm;
        }

        // Search products with fuzzy matching
        const results = this.advancedProductSearch(searchTerm);
        
        if (results.length > 0) {
            // Navigate to products section if not already there
            if (this.currentSection !== 'products') {
                this.navigateToSection('products');
            }
            
            // Display filtered results
            this.displayProducts(results);
            this.showNotification(`Found ${results.length} products matching "${searchTerm}"`, 'success');
        } else {
            this.showNotification(`No products found for "${searchTerm}". Try a different search term.`, 'warning');
        }
    }
    // Enhanced voice matching functions
getPhoneticCode(word) {
    // Simple Soundex-like algorithm for phonetic matching
    if (!word) return '';
    
    word = word.toLowerCase().replace(/[^a-z]/g, '');
    if (word.length === 0) return '';
    
    // Remove silent letters and common endings
    word = word.replace(/[hw]/g, '');
    word = word.replace(/(s|es|ed|ing|ly|er|est)$/g, '');
    
    // Group similar sounds
    const soundMap = {
        'ph': 'f', 'gh': 'f', 'ck': 'k', 'qu': 'k',
        'x': 'ks', 'z': 's', 'c': 'k', 'j': 'g',
        'y': 'i', 'oo': 'u', 'ee': 'i', 'ea': 'i'
    };
    
    Object.keys(soundMap).forEach(key => {
        word = word.replace(new RegExp(key, 'g'), soundMap[key]);
    });
    
    // Remove consecutive duplicates
    return word.replace(/(.)\1+/g, '$1');
}

levenshteinDistance(str1, str2) {
    // Calculate edit distance between two strings
    const matrix = [];
    
    for (let i = 0; i <= str2.length; i++) {
        matrix[i] = [i];
    }
    
    for (let j = 0; j <= str1.length; j++) {
        matrix[0][j] = j;
    }
    
    for (let i = 1; i <= str2.length; i++) {
        for (let j = 1; j <= str1.length; j++) {
            if (str2.charAt(i - 1) === str1.charAt(j - 1)) {
                matrix[i][j] = matrix[i - 1][j - 1];
            } else {
                matrix[i][j] = Math.min(
                    matrix[i - 1][j - 1] + 1,
                    matrix[i][j - 1] + 1,
                    matrix[i - 1][j] + 1
                );
            }
        }
    }
    
    return matrix[str2.length][str1.length];
}

normalizeForComparison(text) {
    // Normalize text for better matching
    return text.toLowerCase()
        .replace(/[^\w\s]/g, '') // Remove punctuation
        .replace(/\s+/g, ' ') // Normalize spaces
        .replace(/(s|es|ies|ves)$/g, '') // Handle plurals
        .replace(/(ed|ing|er|est|ly)$/g, '') // Handle common endings
        .trim();
}

getWordVariations(word) {
    // Generate common variations of a word
    const variations = [word];
    const normalized = this.normalizeForComparison(word);
    
    // Add singular/plural variations
    if (word.endsWith('s') && word.length > 3) {
        variations.push(word.slice(0, -1)); // Remove 's'
        variations.push(word.slice(0, -2)); // Remove 'es'
    } else {
        variations.push(word + 's');
        variations.push(word + 'es');
    }
    
    // Add common phonetic variations
    const phoneticVariations = {
        'ph': 'f', 'f': 'ph', 'ck': 'k', 'k': 'ck',
        'c': 'k', 'z': 's', 's': 'z', 'i': 'y', 'y': 'i'
    };
    
    Object.keys(phoneticVariations).forEach(from => {
        if (word.includes(from)) {
            variations.push(word.replace(new RegExp(from, 'g'), phoneticVariations[from]));
        }
    });
    
    return [...new Set(variations)]; // Remove duplicates
}

calculateSimilarityScore(spokenWord, productName) {
    // Calculate comprehensive similarity score
    const spoken = this.normalizeForComparison(spokenWord);
    const product = this.normalizeForComparison(productName);
    
    let maxScore = 0;
    
    // Direct comparison
    if (spoken === product) return 1.0;
    if (product.includes(spoken) || spoken.includes(product)) {
        maxScore = Math.max(maxScore, 0.8);
    }
    
    // Phonetic comparison
    const spokenPhonetic = this.getPhoneticCode(spoken);
    const productPhonetic = this.getPhoneticCode(product);
    if (spokenPhonetic === productPhonetic && spokenPhonetic.length > 2) {
        maxScore = Math.max(maxScore, 0.7);
    }
    
    // Edit distance comparison
    const editDistance = this.levenshteinDistance(spoken, product);
    const maxLength = Math.max(spoken.length, product.length);
    const editScore = maxLength > 0 ? 1 - (editDistance / maxLength) : 0;
    maxScore = Math.max(maxScore, editScore * 0.6);
    
    // Word variations comparison
    const spokenVariations = this.getWordVariations(spoken);
    const productVariations = this.getWordVariations(product);
    
    for (const spokenVar of spokenVariations) {
        for (const productVar of productVariations) {
            if (spokenVar === productVar) {
                maxScore = Math.max(maxScore, 0.75);
            }
            if (spokenVar.includes(productVar) || productVar.includes(spokenVar)) {
                maxScore = Math.max(maxScore, 0.6);
            }
        }
    }
    
    return maxScore;
}
advancedProductSearch(searchTerm) {
    if (!this.products || this.products.length === 0) return [];

    const term = searchTerm.toLowerCase().trim();
    const results = [];

    this.products.forEach(product => {
        let score = 0;
        const name = product.name.toLowerCase();
        const category = product.category.toLowerCase();
        const description = (product.description || '').toLowerCase();

        // Enhanced scoring system
        
        // 1. Exact matches get highest score
        if (name === term) score += 100;
        else if (name.includes(term)) score += 70;
        
        // 2. Category matching
        if (category === term) score += 60;
        else if (category.includes(term)) score += 30;
        
        // 3. Description matching
        if (description.includes(term)) score += 20;

        // 4. Enhanced similarity scoring for voice recognition
        const nameSimilarity = this.calculateSimilarityScore(term, name);
        const categorySimilarity = this.calculateSimilarityScore(term, category);
        
        score += nameSimilarity * 80; // Weight name similarity highly
        score += categorySimilarity * 40; // Weight category similarity moderately

        // 5. Word-by-word matching for multi-word products
        const nameWords = name.split(/\s+/);
        const termWords = term.split(/\s+/);
        
        for (const termWord of termWords) {
            for (const nameWord of nameWords) {
                const wordSimilarity = this.calculateSimilarityScore(termWord, nameWord);
                if (wordSimilarity > 0.6) {
                    score += wordSimilarity * 30;
                }
            }
        }

        // 6. Partial word matching (for brand names, etc.)
        const termParts = term.split('');
        const nameParts = name.split('');
        let consecutiveMatches = 0;
        let maxConsecutive = 0;
        
        for (let i = 0; i < Math.min(termParts.length, nameParts.length); i++) {
            if (termParts[i] === nameParts[i]) {
                consecutiveMatches++;
                maxConsecutive = Math.max(maxConsecutive, consecutiveMatches);
            } else {
                consecutiveMatches = 0;
            }
        }
        
        if (maxConsecutive >= 3) {
            score += maxConsecutive * 5;
        }

        // Only include products with meaningful similarity
        if (score > 15) { // Lowered threshold for better voice recognition
            results.push({ ...product, searchScore: score });
        }
    });

    // Sort by score and return
    return results.sort((a, b) => b.searchScore - a.searchScore);
}

    fuzzyMatch(str, pattern) {
        const strLen = str.length;
        const patLen = pattern.length;
        
        if (patLen === 0) return 0;
        if (strLen === 0) return 0;

        let matches = 0;
        let j = 0;

        for (let i = 0; i < strLen && j < patLen; i++) {
            if (str[i] === pattern[j]) {
                matches++;
                j++;
            }
        }

        return matches / patLen;
    }
    
    findProductByName(name) {
        return this.products.find(p => 
            p.name.toLowerCase() === name || 
            p.name.toLowerCase().includes(name)
        );
    }

    findBestProductMatch(command) {
        let bestMatch = null;
        let bestScore = 0;

        this.products.forEach(product => {
            const score = this.fuzzyMatch(product.name.toLowerCase(), command);
            if (score > bestScore && score > 0.5) {
                bestScore = score;
                bestMatch = product;
            }
        });

        return bestMatch;
    }

    highlightProduct(product) {
        this.navigateToSection('products');
        setTimeout(() => {
            const productElement = document.querySelector(`[data-product-id="${product.id}"]`);
            if (productElement) {
                productElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                productElement.classList.add('ring-4', 'ring-primary');
                setTimeout(() => {
                    productElement.classList.remove('ring-4', 'ring-primary');
                }, 3000);
            }
        }, 500);
        
        this.showNotification(`Found: ${product.name}`, 'success');
    }

    showVoiceHelp() {
        const helpMessage = `🎙️ Voice Commands Available:

NAVIGATION:
• "Show dashboard" - Go to main dashboard
• "Show products" - View product inventory
• "Show sales" - Open point of sale
• "Show transactions" - View transaction history

SEARCH:
• "Search for [product]" - Find specific products
• "Find [product name]" - Smart product search
• "Where is [item]" - Locate products

ACTIONS:
• "Add [product] to cart" - Add items to shopping cart
• "Remove [product] from cart" - Remove from cart

PREDICTIONS:
• "Predict sales" - Open sales forecasting
• "Predict stock" - Open inventory predictions

Say "help" anytime for this guide!`;

        this.showNotification(helpMessage, 'info', 10000);
    }
    cleanVoiceInput(input) {
        // Clean up common voice recognition errors and artifacts
        let cleaned = input.toLowerCase().trim();
        
        // Remove common voice command artifacts
        const artifacts = [
            'um', 'uh', 'er', 'ah', 'like', 'you know',
            'please', 'can you', 'could you', 'would you'
        ];
        
        artifacts.forEach(artifact => {
            cleaned = cleaned.replace(new RegExp(`\\b${artifact}\\b`, 'g'), '');
        });
        
        // Fix common voice recognition errors
        const corrections = {
            'bannana': 'banana',
            'banannas': 'banana',
            'bannanas': 'banana',
            'tomatos': 'tomato',
            'potatos': 'potato',
            'chiken': 'chicken',
            'chickin': 'chicken',
            'bred': 'bread',
            'bead': 'bread',
            'milk': 'milk',
            'melk': 'milk',
            'coca cola': 'coke',
            'cocacola': 'coke',
            'pepsi cola': 'pepsi'
        };
        
        Object.keys(corrections).forEach(error => {
            cleaned = cleaned.replace(new RegExp(`\\b${error}\\b`, 'g'), corrections[error]);
        });
        
        // Normalize spaces and remove extra characters
        cleaned = cleaned.replace(/\s+/g, ' ').trim();
        
        return cleaned;
    }
    // Transaction Management
    async loadTransactions() {
        try {
            const response = await fetch('/api/transactions');
            const data = await response.json();
            
            if (data.success) {
                this.transactions = data.transactions;
                this.displayTransactions(this.transactions);
                this.updateTransactionStats();
            }
        } catch (error) {
            console.error('Error loading transactions:', error);
            // For demo, create some mock transactions
            this.createMockTransactions();
        }
    }

    createMockTransactions() {
        // Create mock transactions for demo
        const mockTransactions = [];
        const today = new Date();
        
        for (let i = 0; i < 20; i++) {
            const date = new Date(today);
            date.setDate(date.getDate() - Math.floor(Math.random() * 30));
            
            mockTransactions.push({
                id: i + 1,
                date: date.toISOString(),
                customer_name: `Customer ${i + 1}`,
                payment_method: ['cash', 'card', 'digital'][Math.floor(Math.random() * 3)],
                total_amount: (Math.random() * 100 + 10).toFixed(2),
                items: [
                    {
                        name: `Product ${i + 1}`,
                        quantity: Math.floor(Math.random() * 3) + 1,
                        price: (Math.random() * 20 + 5).toFixed(2)
                    }
                ]
            });
        }
        
        this.transactions = mockTransactions;
        this.displayTransactions(this.transactions);
        this.updateTransactionStats();
    }

    displayTransactions(transactions) {
        const container = document.getElementById('transactionsList');
        if (!container) return;

        if (transactions.length === 0) {
            container.innerHTML = `
                <div class="p-8 text-center text-gray-500">
                    <i class="fas fa-receipt text-4xl mb-4"></i>
                    <p>No transactions found</p>
                </div>
            `;
            return;
        }

        container.innerHTML = transactions.map(transaction => `
            <div class="p-6 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors cursor-pointer" 
                 onclick="smartRetail.showReceipt(${transaction.id})">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-4">
                        <div class="w-12 h-12 bg-primary/10 rounded-full flex items-center justify-center">
                            <i class="fas fa-receipt text-primary"></i>
                        </div>
                        <div>
                            <h4 class="font-medium text-gray-900 dark:text-white">
                                ${transaction.customer_name || 'Walk-in Customer'}
                            </h4>
                            <p class="text-sm text-gray-500">
                                ${new Date(transaction.date).toLocaleDateString()} • 
                                ${new Date(transaction.date).toLocaleTimeString()}
                            </p>
                        </div>
                    </div>
                    <div class="text-right">
                        <p class="font-semibold text-gray-900 dark:text-white">$${transaction.total_amount}</p>
                        <p class="text-sm text-gray-500 capitalize">${transaction.payment_method}</p>
                    </div>
                </div>
            </div>
        `).join('');

        // Update recent transactions in dashboard
        this.updateRecentTransactions(transactions.slice(0, 5));
    }

    updateRecentTransactions(recentTransactions) {
        const container = document.getElementById('recentTransactionsList');
        if (!container) return;

        container.innerHTML = recentTransactions.map(transaction => `
            <div class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700 rounded-xl cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors"
                 onclick="smartRetail.showReceipt(${transaction.id})">
                <div class="flex items-center space-x-3">
                    <div class="w-8 h-8 bg-primary text-white rounded-full flex items-center justify-center text-sm">
                        <i class="fas fa-receipt"></i>
                    </div>
                    <div>
                        <h4 class="font-medium text-gray-900 dark:text-white text-sm">
                            ${transaction.customer_name || 'Walk-in'}
                        </h4>
                        <p class="text-xs text-gray-500">
                            ${new Date(transaction.date).toLocaleDateString()}
                        </p>
                    </div>
                </div>
                <div class="text-right">
                    <p class="font-semibold text-gray-900 dark:text-white text-sm">$${transaction.total_amount}</p>
                    <p class="text-xs text-gray-500">${transaction.payment_method}</p>
                </div>
            </div>
        `).join('');
    }

    updateTransactionStats() {
        const todayTransactions = this.transactions.filter(t => {
            const transactionDate = new Date(t.date).toDateString();
            const today = new Date().toDateString();
            return transactionDate === today;
        });

        const todaysBills = todayTransactions.length;
        const todaysAmount = todayTransactions.reduce((sum, t) => sum + parseFloat(t.total_amount), 0);

        const billsElement = document.getElementById('todaysBills');
        const amountElement = document.getElementById('todaysAmount');
        const totalElement = document.getElementById('totalTransactions');

        if (billsElement) billsElement.textContent = todaysBills;
        if (amountElement) amountElement.textContent = `$${todaysAmount.toFixed(2)}`;
        if (totalElement) totalElement.textContent = this.transactions.length;
    }

    showReceipt(transactionId) {
        const transaction = this.transactions.find(t => t.id === transactionId);
        if (!transaction) return;

        const receiptContent = document.getElementById('receiptContent');
        const receiptModal = document.getElementById('receiptModal');

        if (receiptContent && receiptModal) {
            receiptContent.innerHTML = this.generateReceiptHTML(transaction);
            receiptModal.classList.remove('hidden');
        }
    }

    generateReceiptHTML(transaction) {
        return `
            <div class="text-center mb-4">
                <h2 class="text-xl font-bold">Smart Retail Store</h2>
                <p class="text-sm text-gray-600">123 Main Street, City, State</p>
                <p class="text-sm text-gray-600">Phone: (555) 123-4567</p>
                <hr class="my-2">
            </div>
            
            <div class="mb-4">
                <div class="flex justify-between text-sm">
                    <span>Receipt #:</span>
                    <span>${transaction.id.toString().padStart(6, '0')}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span>Date:</span>
                    <span>${new Date(transaction.date).toLocaleDateString()}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span>Time:</span>
                    <span>${new Date(transaction.date).toLocaleTimeString()}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span>Customer:</span>
                    <span>${transaction.customer_name || 'Walk-in Customer'}</span>
                </div>
            </div>

            <hr class="my-2">
            
            <div class="mb-4">
                <h3 class="font-semibold mb-2">Items:</h3>
                ${transaction.items.map(item => `
                    <div class="flex justify-between text-sm mb-1">
                        <span>${item.name} x${item.quantity}</span>
                        <span>$${(item.price * item.quantity).toFixed(2)}</span>
                    </div>
                `).join('')}
            </div>

            <hr class="my-2">
            
            <div class="space-y-1">
                <div class="flex justify-between font-semibold">
                    <span>Total:</span>
                    <span>$${transaction.total_amount}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span>Payment Method:</span>
                    <span class="capitalize">${transaction.payment_method}</span>
                </div>
            </div>

            <div class="text-center mt-4 text-xs text-gray-500">
                <p>Thank you for your business!</p>
                <p>Visit us again soon</p>
            </div>
        `;
    }

    printReceipt() {
        const receiptContent = document.getElementById('receiptContent');
        if (receiptContent) {
            const printWindow = window.open('', '', 'height=600,width=800');
            printWindow.document.write(`
                <html>
                <head>
                    <title>Receipt</title>
                    <style>
                        body { font-family: Arial, sans-serif; font-size: 12px; }
                        .receipt { max-width: 300px; margin: 0 auto; }
                    </style>
                </head>
                <body>
                    <div class="receipt">${receiptContent.innerHTML}</div>
                </body>
                </html>
            `);
            printWindow.document.close();
            printWindow.focus();
            printWindow.print();
            printWindow.close();
        }
    }

    filterTransactions() {
        const dateFilter = document.getElementById('transactionDateFilter')?.value;
        const paymentFilter = document.getElementById('paymentMethodFilter')?.value;

        let filteredTransactions = [...this.transactions];

        if (dateFilter) {
            filteredTransactions = filteredTransactions.filter(t => {
                const transactionDate = new Date(t.date).toISOString().split('T')[0];
                return transactionDate === dateFilter;
            });
        }

        if (paymentFilter && paymentFilter !== 'all') {
            filteredTransactions = filteredTransactions.filter(t => 
                t.payment_method === paymentFilter
            );
        }

        this.displayTransactions(filteredTransactions);
    }

    // Enhanced Dashboard Data Loading
    async loadDashboardData(days = 30) {
        try {
            this.showNotification('Loading dashboard data...', 'info', 1000);
            
            const response = await fetch(`/api/analytics/dashboard?days=${days}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success && data.analytics) {
                this.updateDashboardKPIs(data.analytics.overview || {});
                this.updateDashboardCharts(data.analytics || {});
                this.updateTopProducts(data.analytics.top_products || []);
                this.showNotification('Dashboard data loaded successfully!', 'success', 1000);
            } else {
                throw new Error('Invalid response format');
            }
        } catch (error) {
            console.error('Error loading dashboard data:', error);
            this.showNotification('Error loading dashboard data. Using sample data.', 'warning');
            
            // Load sample data as fallback
            this.loadSampleDashboardData();
        }
    }
    loadSampleDashboardData() {
        const sampleAnalytics = {
            overview: {
                total_revenue: 1250.00,
                total_transactions: 45,
                avg_transaction_value: 27.78,
                total_products: 25,
                low_stock_products: 3,
                out_of_stock_products: 1
            },
            top_products: [
                { name: 'Sample Product 1', total_sold: 15, total_revenue: 300.00 },
                { name: 'Sample Product 2', total_sold: 12, total_revenue: 240.00 }
            ],
            category_sales: [
                { category: 'Electronics', revenue: 500.00 },
                { category: 'Clothing', revenue: 300.00 },
                { category: 'Food', revenue: 450.00 }
            ],
            daily_sales: [
                { date: '2024-01-01', revenue: 150.00, transactions: 5 },
                { date: '2024-01-02', revenue: 200.00, transactions: 8 },
                { date: '2024-01-03', revenue: 180.00, transactions: 6 }
            ]
        };
        
        this.updateDashboardKPIs(sampleAnalytics.overview);
        this.updateDashboardCharts(sampleAnalytics);
        this.updateTopProducts(sampleAnalytics.top_products);
    }
    updateDashboardKPIs(overview) {
        const elements = {
            'totalRevenue': `$${overview.total_revenue.toFixed(2)}`,
            'totalSales': overview.total_transactions,
            'totalProducts': overview.total_products,
            'lowStockAlert': `${overview.low_stock_products} low stock`
        };

        Object.entries(elements).forEach(([id, value]) => {
            const element = document.getElementById(id);
            if (element) element.textContent = value;
        });
        
        // Update growth percentages
        const growthElements = {
            'revenueGrowth': `${(Math.random() * 20 - 5).toFixed(1)}%`,
            'salesGrowth': `${(Math.random() * 15 - 3).toFixed(1)}%`
        };

        Object.entries(growthElements).forEach(([id, value]) => {
            const element = document.getElementById(id);
            if (element) element.textContent = value;
        });
    }

    updateDashboardCharts(analytics) {
        // Ensure Chart.js is loaded
        if (typeof Chart === 'undefined') {
            console.error('Chart.js not loaded');
            return;
        }
    
        // Sales Trend Chart with error handling
        const salesTrendCanvas = document.getElementById('salesTrendChart');
        if (salesTrendCanvas && analytics.daily_sales && analytics.daily_sales.length > 0) {
            try {
                if (this.charts.salesTrend) {
                    this.charts.salesTrend.destroy();
                }
                
                const salesTrendData = {
                    labels: analytics.daily_sales.map(d => new Date(d.date).toLocaleDateString()),
                    datasets: [{
                        label: 'Revenue',
                        data: analytics.daily_sales.map(d => Number(d.revenue) || 0),
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                };
    
                this.charts.salesTrend = new Chart(salesTrendCanvas.getContext('2d'), {
                    type: 'line',
                    data: salesTrendData,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                display: false
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                grid: {
                                    color: 'rgba(0,0,0,0.1)'
                                }
                            },
                            x: {
                                grid: {
                                    display: false
                                }
                            }
                        }
                    }
                });
            } catch (error) {
                console.error('Sales trend chart error:', error);
            }
        } else {
            // Create empty chart with sample data
            this.createEmptyChart('salesTrendChart', 'line');
        }
    
        // Category Chart with error handling
        const categoryCanvas = document.getElementById('categoryChart');
        if (categoryCanvas && analytics.category_sales && analytics.category_sales.length > 0) {
            try {
                if (this.charts.category) {
                    this.charts.category.destroy();
                }
    
                const categoryData = {
                    labels: analytics.category_sales.map(c => c.category),
                    datasets: [{
                        data: analytics.category_sales.map(c => Number(c.revenue) || 0),
                        backgroundColor: [
                            '#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444'
                        ]
                    }]
                };
    
                this.charts.category = new Chart(categoryCanvas.getContext('2d'), {
                    type: 'doughnut',
                    data: categoryData,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom'
                            }
                        }
                    }
                });
            } catch (error) {
                console.error('Category chart error:', error);
            }
        } else {
            // Create empty chart with sample data
            this.createEmptyChart('categoryChart', 'doughnut');
        }
    }
    createEmptyChart(canvasId, type) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
    
        const ctx = canvas.getContext('2d');
        
        const sampleData = type === 'line' ? {
            labels: ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5'],
            datasets: [{
                label: 'Sample Data',
                data: [10, 20, 15, 25, 30],
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                tension: 0.4,
                fill: true
            }]
        } : {
            labels: ['Category A', 'Category B', 'Category C'],
            datasets: [{
                data: [30, 50, 20],
                backgroundColor: ['#6366f1', '#8b5cf6', '#06b6d4']
            }]
        };
    
        new Chart(ctx, {
            type: type,
            data: sampleData,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: type === 'doughnut',
                        position: 'bottom'
                    }
                },
                scales: type === 'line' ? {
                    y: { beginAtZero: true },
                    x: { grid: { display: false } }
                } : {}
            }
        });
    }
    updateTopProducts(topProducts) {
        const container = document.getElementById('topProductsList');
        if (!container) return;

        container.innerHTML = topProducts.map((product, index) => `
            <div class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700 rounded-xl">
                <div class="flex items-center space-x-3">
                    <div class="w-8 h-8 bg-primary text-white rounded-full flex items-center justify-center text-sm font-bold">
                        ${index + 1}
                    </div>
                    <div>
                        <h4 class="font-medium text-gray-900 dark:text-white">${product.name}</h4>
                        <p class="text-sm text-gray-500">${product.total_sold} units sold</p>
                    </div>
                </div>
                <div class="text-right">
                    <p class="font-semibold text-gray-900 dark:text-white">$${product.total_revenue.toFixed(2)}</p>
                </div>
            </div>
        `).join('');
    }

    // Products Management
    async loadProducts() {
        try {
            const response = await fetch('/api/products');
            const data = await response.json();
            
            if (data.success) {
                this.products = data.products;
                this.updateVoiceCommands(); // Update voice command vocabulary
                this.displayProducts(data.products);
                this.updateCategoryFilter(data.products);
            }
        } catch (error) {
            console.error('Error loading products:', error);
            this.showNotification('Error loading products', 'error');
        }
    }

    updateVoiceCommands() {
        // Update voice command vocabulary with product names
        this.voiceCommands.products = this.products.map(p => p.name.toLowerCase());
    }

    displayProducts(products) {
        const container = document.getElementById('productsGrid');
        if (!container) return;

        container.innerHTML = products.map(product => `
            <div class="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg card-hover" data-product-id="${product.id}">
                <div class="aspect-square bg-gray-100 dark:bg-gray-700 rounded-xl mb-4 flex items-center justify-center">
                    ${product.image_url ? 
                        `<img src="${product.image_url}" alt="${product.name}" class="w-full h-full object-cover rounded-xl">` :
                        `<i class="fas fa-box text-4xl text-gray-400"></i>`
                    }
                </div>
                <h3 class="font-semibold text-gray-900 dark:text-white mb-2">${product.name}</h3>
                <p class="text-sm text-gray-500 mb-3">${product.category}</p>
                <div class="flex items-center justify-between mb-4">
                    <span class="text-xl font-bold text-primary">$${product.price.toFixed(2)}</span>
                    <span class="text-sm ${product.quantity <= product.low_stock_alert ? 'text-red-500' : 'text-green-500'}">
                        Stock: ${product.quantity}
                    </span>
                </div>
                <div class="flex space-x-2">
                    <button onclick="smartRetail.editProduct(${product.id})" class="flex-1 py-2 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors">
                        <i class="fas fa-edit mr-1"></i>Edit
                    </button>
                    <button onclick="smartRetail.addToCart(${product.id})" class="flex-1 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors">
                        <i class="fas fa-cart-plus mr-1"></i>Add
                    </button>
                </div>
            </div>
        `).join('');
    }

    updateCategoryFilter(products) {
        const categories = [...new Set(products.map(p => p.category))];
        const select = document.getElementById('categoryFilter');
        if (!select) return;
        
        select.innerHTML = '<option value="all">All Categories</option>' +
            categories.map(cat => `<option value="${cat}">${cat}</option>`).join('');
        
        select.addEventListener('change', (e) => {
            const filtered = e.target.value === 'all' ? 
                products : 
                products.filter(p => p.category === e.target.value);
            this.displayProducts(filtered);
        });
    }

    // Sales Processing
    addToCart(productId) {
        const product = this.products.find(p => p.id === productId);
        if (!product) return;

        const existingItem = this.cart.find(item => item.product_id === productId);
        if (existingItem) {
            if (existingItem.quantity < product.quantity) {
                existingItem.quantity++;
            } else {
                this.showNotification('Not enough stock available', 'warning');
                return;
            }
        } else {
            this.cart.push({
                product_id: productId,
                name: product.name,
                price: product.price,
                quantity: 1,
                available_stock: product.quantity
            });
        }

        this.updateCartDisplay();
        this.showNotification(`${product.name} added to cart`, 'success');
    }

    updateCartDisplay() {
        const container = document.getElementById('shoppingCart');
        if (!container) return;

        const total = this.cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);

        container.innerHTML = this.cart.map(item => `
            <div class="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                <div class="flex-1">
                    <h4 class="font-medium text-sm text-gray-900 dark:text-white">${item.name}</h4>
                    <p class="text-xs text-gray-500">$${item.price.toFixed(2)} each</p>
                </div>
                <div class="flex items-center space-x-2">
                    <button onclick="smartRetail.updateCartQuantity(${item.product_id}, -1)" class="w-6 h-6 bg-gray-200 dark:bg-gray-600 rounded text-xs">-</button>
                    <span class="text-sm font-medium w-8 text-center">${item.quantity}</span>
                    <button onclick="smartRetail.updateCartQuantity(${item.product_id}, 1)" class="w-6 h-6 bg-gray-200 dark:bg-gray-600 rounded text-xs">+</button>
                    <button onclick="smartRetail.removeFromCart(${item.product_id})" class="w-6 h-6 bg-red-500 text-white rounded text-xs">×</button>
                </div>
            </div>
        `).join('');

        const totalElement = document.getElementById('cartTotal');
        if (totalElement) {
            totalElement.textContent = `$${total.toFixed(2)}`;
        }
    }

    updateCartQuantity(productId, change) {
        const item = this.cart.find(i => i.product_id === productId);
        if (!item) return;

        const newQuantity = item.quantity + change;
        
        if (newQuantity <= 0) {
            this.removeFromCart(productId);
        } else if (newQuantity <= item.available_stock) {
            item.quantity = newQuantity;
            this.updateCartDisplay();
        } else {
            this.showNotification('Not enough stock available', 'warning');
        }
    }

    removeFromCart(productId) {
        this.cart = this.cart.filter(item => item.product_id !== productId);
        this.updateCartDisplay();
    }

    addProductToCartByVoice(productName) {
        const product = this.findBestProductMatch(productName);
        
        if (product) {
            this.addToCart(product.id);
            this.showNotification(`Added ${product.name} to cart via voice command`, 'success');
        } else {
            this.showNotification(`Product "${productName}" not found. Try saying the exact product name.`, 'warning');
        }
    }

    removeProductFromCartByVoice(productName) {
        const cartItem = this.cart.find(item => 
            item.name.toLowerCase().includes(productName.toLowerCase())
        );
        
        if (cartItem) {
            this.removeFromCart(cartItem.product_id);
            this.showNotification(`Removed ${cartItem.name} from cart via voice command`, 'success');
        } else {
            this.showNotification(`Product "${productName}" not found in cart`, 'warning');
        }
    }

    async processSale() {
        if (this.cart.length === 0) {
            this.showNotification('Cart is empty', 'warning');
            return;
        }

        const customerName = document.getElementById('customerName')?.value || '';
        const paymentMethod = document.getElementById('paymentMethod')?.value || 'cash';

        const saleData = {
            items: this.cart.map(item => ({
                product_id: item.product_id,
                quantity: item.quantity,
                unit_price: item.price,
                total_amount: item.price * item.quantity
            })),
            customer_name: customerName,
            payment_method: paymentMethod
        };

        try {
            const response = await fetch('/api/sales', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(saleData)
            });

            const result = await response.json();
            
            if (result.success) {
                // Create a transaction record for display
                const transaction = {
                    id: Date.now(), // Temporary ID
                    date: new Date().toISOString(),
                    customer_name: customerName,
                    payment_method: paymentMethod,
                    total_amount: this.cart.reduce((sum, item) => sum + (item.price * item.quantity), 0).toFixed(2),
                    items: this.cart.map(item => ({
                        name: item.name,
                        quantity: item.quantity,
                        price: item.price
                    }))
                };

                this.transactions.unshift(transaction);
                this.updateTransactionStats();
                
                this.showNotification('Sale processed successfully!', 'success');
                this.cart = [];
                this.updateCartDisplay();
                
                const customerNameInput = document.getElementById('customerName');
                if (customerNameInput) customerNameInput.value = '';
                
                this.loadProducts(); // Refresh product quantities
                
                // Show receipt
                this.showReceipt(transaction.id);
            } else {
                this.showNotification('Error processing sale', 'error');
            }
        } catch (error) {
            console.error('Error processing sale:', error);
            this.showNotification('Error processing sale', 'error');
        }
    }

    // AI Predictions
    async handleSalesPrediction(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            const response = await fetch('/api/ml/predict/sales', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                const elements = {
                    'predictedSales': result.prediction.toFixed(2),
                    'salesConfidence': `${(result.confidence * 100).toFixed(1)}%`,
                    'expectedRevenue': `$${result.insights.expected_revenue.toFixed(2)}`,
                    'salesRecommendation': result.insights.recommendation
                };

                Object.entries(elements).forEach(([id, value]) => {
                    const element = document.getElementById(id);
                    if (element) element.textContent = value;
                });

                const resultDiv = document.getElementById('salesPredictionResult');
                if (resultDiv) resultDiv.classList.remove('hidden');
                
                this.showNotification('Sales prediction completed!', 'success');
            } else {
                this.showNotification('Error generating sales prediction', 'error');
            }
        } catch (error) {
            console.error('Error in sales prediction:', error);
            this.showNotification('Error generating sales prediction', 'error');
        }
    }

    async handleStockPrediction(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            const response = await fetch('/api/ml/predict/stock', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                const elements = {
                    'predictedStock': result.stock_needed,
                    'reorderPoint': result.reorder_point,
                    'optimalOrderQty': result.optimal_order_quantity,
                    'daysUntilStockout': result.insights.days_until_stockout,
                    'stockRecommendation': result.insights.recommendation
                };

                Object.entries(elements).forEach(([id, value]) => {
                    const element = document.getElementById(id);
                    if (element) element.textContent = value;
                });

                const resultDiv = document.getElementById('stockPredictionResult');
                if (resultDiv) resultDiv.classList.remove('hidden');
                
                this.showNotification('Stock prediction completed!', 'success');
            } else {
                this.showNotification('Error generating stock prediction', 'error');
            }
        } catch (error) {
            console.error('Error in stock prediction:', error);
            this.showNotification('Error generating stock prediction', 'error');
        }
    }

    loadPredictionData() {
        // Load products for prediction dropdowns
        if (this.products.length > 0) {
            const productSelects = document.querySelectorAll('select[name="product_id"]');
            productSelects.forEach(select => {
                select.innerHTML = '<option value="">Select Product</option>' +
                    this.products.map(p => `<option value="${p.id}">${p.name}</option>`).join('');
            });
        }
    }

    // Search and Filtering
    handleGlobalSearch(query) {
        if (!query.trim()) return;

        const results = this.advancedProductSearch(query);

        if (results.length > 0) {
            if (this.currentSection !== 'products') {
                this.navigateToSection('products');
            }
            this.displayProducts(results);
        }
    }

    executeSearch(query) {
        this.executeAdvancedSearch(query);
    }

    searchProductsForSale(query) {
        const filteredProducts = this.advancedProductSearch(query);
        this.displaySalesProducts(filteredProducts);
    }

    displaySalesProducts(products) {
        const container = document.getElementById('salesProductsGrid');
        if (!container) return;

        container.innerHTML = products.map(product => `
            <div class="bg-gray-50 dark:bg-gray-700 rounded-xl p-4 cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors" 
                 onclick="smartRetail.addToCart(${product.id})">
                <div class="aspect-square bg-gray-200 dark:bg-gray-600 rounded-lg mb-3 flex items-center justify-center">
                    ${product.image_url ? 
                        `<img src="${product.image_url}" alt="${product.name}" class="w-full h-full object-cover rounded-lg">` :
                        `<i class="fas fa-box text-2xl text-gray-400"></i>`
                    }
                </div>
                <h4 class="font-medium text-sm text-gray-900 dark:text-white mb-1">${product.name}</h4>
                <p class="text-xs text-gray-500 mb-2">${product.category}</p>
                <div class="flex justify-between items-center">
                    <span class="font-bold text-primary">$${product.price.toFixed(2)}</span>
                    <span class="text-xs ${product.quantity > product.low_stock_alert ? 'text-green-500' : 'text-red-500'}">
                        ${product.quantity}
                    </span>
                </div>
            </div>
        `).join('');
    }

    loadSalesData() {
        this.displaySalesProducts(this.products);
    }

    // Utility Functions
    setupThemeToggle() {
        const themeToggle = document.getElementById('themeToggle');
        if (!themeToggle) return;

        const html = document.documentElement;

        themeToggle.addEventListener('click', () => {
            if (html.classList.contains('dark')) {
                html.classList.remove('dark');
                localStorage.setItem('theme', 'light');
            } else {
                html.classList.add('dark');
                localStorage.setItem('theme', 'dark');
            }
        });

        // Load saved theme
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme === 'dark') {
            html.classList.add('dark');
        }
    }

    initializeCharts() {
        // Initialize empty charts with basic configuration
        if (typeof Chart !== 'undefined') {
            Chart.defaults.color = '#6b7280';
            Chart.defaults.borderColor = '#e5e7eb';
        }
    }

    showNotification(message, type = 'info', duration = 3000) {
        const toast = document.getElementById('notificationToast');
        const icon = document.getElementById('toastIcon');
        const messageEl = document.getElementById('toastMessage');

        if (!toast || !icon || !messageEl) return;

        messageEl.textContent = message;

        // Set icon and color based on type
        const typeConfig = {
            success: { icon: 'fa-check', color: 'bg-green-500' },
            error: { icon: 'fa-exclamation-triangle', color: 'bg-red-500' },
            warning: { icon: 'fa-exclamation-triangle', color: 'bg-yellow-500' },
            info: { icon: 'fa-info', color: 'bg-blue-500' }
        };

        const config = typeConfig[type] || typeConfig.info;
        icon.className = `flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center ${config.color}`;
        icon.innerHTML = `<i class="fas ${config.icon} text-white text-sm"></i>`;

        toast.classList.remove('hidden');

        setTimeout(() => {
            toast.classList.add('hidden');
        }, duration);
    }

    refreshAllData() {
        this.loadDashboardData();
        this.loadProducts();
        this.loadTransactions();
        this.showNotification('Data refreshed successfully!', 'success');
    }

    // Placeholder methods for missing functionality
    editProduct(productId) {
        this.showNotification('Edit product functionality coming soon!', 'info');
    }

    showAddProductModal() {
        this.showNotification('Add product modal coming soon!', 'info');
    }

    loadAnalytics() {
        this.showNotification('Loading analytics...', 'info');
    }
}

// Initialize the application
let smartRetail;
document.addEventListener('DOMContentLoaded', () => {
    smartRetail = new SmartRetailApp();
    
    // Make it globally accessible for onclick handlers
    window.smartRetail = smartRetail;
});

// Close notification toast
document.addEventListener('click', (e) => {
    if (e.target.id === 'closeToast') {
        const toast = document.getElementById('notificationToast');
        if (toast) toast.classList.add('hidden');
    }
});
