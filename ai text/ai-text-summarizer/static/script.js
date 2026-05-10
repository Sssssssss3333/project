document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('summarize-form');
    const textInput = document.getElementById('text-input');
    const wordCountDisplay = document.getElementById('word-count-display');
    const fileInput = document.getElementById('pdf-upload');
    const fileNameDisplay = document.getElementById('file-name');
    const loadingSection = document.getElementById('loading');
    const resultSection = document.getElementById('result-section');
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');
    const summaryContent = document.getElementById('summary-content');
    const extractedTextContent = document.getElementById('extracted-text-content');
    const copyBtn = document.getElementById('copy-btn');
    const downloadBtn = document.getElementById('download-btn');
    const submitBtn = document.getElementById('submit-btn');

    // Theme Switcher Logic
    const toggleSwitch = document.querySelector('.theme-switch input[type="checkbox"]');
    
    // Check for saved user preference
    const currentTheme = localStorage.getItem('theme');
    if (currentTheme) {
        document.documentElement.setAttribute('data-theme', currentTheme);
        if (currentTheme === 'dark') {
            toggleSwitch.checked = true;
        }
    }

    toggleSwitch.addEventListener('change', function(e) {
        if (e.target.checked) {
            document.documentElement.setAttribute('data-theme', 'dark');
            localStorage.setItem('theme', 'dark');
        } else {
            document.documentElement.setAttribute('data-theme', 'light');
            localStorage.setItem('theme', 'light');
        }
    });

    // Word count update
    textInput.addEventListener('input', () => {
        const text = textInput.value.trim();
        const words = text ? text.split(/\s+/).length : 0;
        wordCountDisplay.textContent = words;
    });

    // File upload visual feedback update
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            const fileName = e.target.files[0].name;
            fileNameDisplay.textContent = fileName;
        } else {
            fileNameDisplay.textContent = 'Choose a PDF or drag it here';
        }
    });

    // Form submission handler
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Hide previous errors or results
        errorContainer.classList.add('hidden');
        resultSection.classList.add('hidden');

        // Basic validation
        if (!textInput.value.trim() && fileInput.files.length === 0) {
            errorMessage.textContent = 'Please enter some text or upload a PDF document.';
            errorContainer.classList.remove('hidden');
            return;
        }

        // Set UI to loading state
        submitBtn.disabled = true;
        loadingSection.classList.remove('hidden');

        // Prepare form data for fetch request
        const formData = new FormData(form);

        try {
            const response = await fetch('/summarize', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                // Determine if it's an API Key error
                if (data.error && data.error.includes('Incorrect API key') || data.error.includes('invalid_api_key')) {
                    throw new Error("OpenAI API Key is missing or invalid. Please update the .env file with your actual API key.");
                }
                throw new Error(data.error || 'Something went wrong during summarization.');
            }

            // Render successful results
            summaryContent.innerHTML = formatText(data.summary);
            extractedTextContent.textContent = data.extracted_text;
            resultSection.classList.remove('hidden');

            // Scroll down smoothly to show results
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

        } catch (error) {
            // Show error in the UI gracefully
            errorMessage.textContent = error.message;
            errorContainer.classList.remove('hidden');
            errorContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } finally {
            // Revert UI from loading state
            submitBtn.disabled = false;
            loadingSection.classList.add('hidden');
        }
    });

    // Copy to clipboard functionality
    copyBtn.addEventListener('click', () => {
        const textToCopy = summaryContent.innerText;
        navigator.clipboard.writeText(textToCopy).then(() => {
            const originalHTML = copyBtn.innerHTML;
            copyBtn.innerHTML = '<i class="fas fa-check"></i> Copied!';
            setTimeout(() => {
                copyBtn.innerHTML = originalHTML;
            }, 2500);
        }).catch(err => {
            console.error('Failed to copy text: ', err);
            alert('Failed to copy to clipboard.');
        });
    });

    // Download functionality
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            if (!summaryContent.innerText.trim()) return; // Don't download empty summary
            
            // Add a visual indicator to the button
            const originalHTML = downloadBtn.innerHTML;
            downloadBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> PDF...';
            downloadBtn.disabled = true;

            // Options for PDF generation
            const opt = {
                margin:       0.5,
                filename:     'AI_Summary.pdf',
                image:        { type: 'jpeg', quality: 0.98 },
                html2canvas:  { scale: 2, useCORS: true },
                jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
            };
            
            // Create a temporary clone to format the PDF nicely
            const elementToPrint = document.createElement('div');
            elementToPrint.style.padding = '20px';
            elementToPrint.style.fontFamily = 'Arial, sans-serif';
            elementToPrint.innerHTML = `
                <h1 style="color: #333; border-bottom: 2px solid #333; padding-bottom: 10px; text-align: center;">AI Generated Summary</h1>
                <div style="font-size: 14px; line-height: 1.6; color: #111; margin-top: 20px;">
                    ${summaryContent.innerHTML}
                </div>
            `;
            
            // Generate PDF
            html2pdf().set(opt).from(elementToPrint).save().then(() => {
                downloadBtn.innerHTML = originalHTML;
                downloadBtn.disabled = false;
            }).catch(err => {
                console.error("PDF generation failed", err);
                downloadBtn.innerHTML = originalHTML;
                downloadBtn.disabled = false;
                alert("Failed to generate PDF. Please try again.");
            });
        });
    }

    // Simple text formatter to handle markdown-style responses from OpenAI and local sumy
    function formatText(text) {
        let formatted = text;

        // Fix inline bullet points that might get merged into one line by sumy
        formatted = formatted.replace(/ \* /g, '\n- ');
        formatted = formatted.replace(/^\* /gm, '- ');

        // Convert bold markdown to HTML strong tags
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Improve Notice styling with a nice colored alert box
        formatted = formatted.replace(
            /<strong>\[Notice:(.*?)\]<\/strong>/g, 
            '<div style="background-color: rgba(79, 70, 229, 0.1); border-left: 4px solid var(--primary-color); padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 0.95rem; color: var(--primary-color);"><strong><i class="fas fa-info-circle"></i> Notice:</strong>$1</div>'
        );
        
        // Convert Markdown bullet points to HTML list elements
        formatted = formatted.replace(/^[-•] (.*)$/gm, '<li>$1</li>');
        
        // Wrap adjacent <li> elements in a <ul>
        if (formatted.includes('<li>')) {
            formatted = formatted.replace(/(<li>.*<\/li>(\n<li>.*<\/li>)*)/g, '<ul style="margin-left: 20px; margin-top: 10px; margin-bottom: 15px; color: var(--text-color);">$&</ul>');
        }

        // Convert double newlines to paragraphs
        formatted = formatted.split(/\n\n+/).map(p => {
            // Avoid wrapping existing HTML elements in paragraph tags
            if (!p.trim().startsWith('<ul') && !p.trim().startsWith('<ol') && !p.trim().startsWith('<div')) {
                return `<p style="margin-bottom: 12px; line-height: 1.7;">${p}</p>`;
            }
            return p;
        }).join('');
        
        return formatted;
    }
});
