// JavaScript for Solar Panel Tilt Angle Prediction App

document.addEventListener('DOMContentLoaded', function() {
    // Form validation and enhancement
    const form = document.getElementById('predictionForm');
    if (form) {
        form.addEventListener('submit', function(e) {
            // Add loading state
            const submitBtn = form.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<span class="loading me-2"></span>Predicting...';
            submitBtn.disabled = true;
            
            // Re-enable button after 3 seconds (in case of error)
            setTimeout(() => {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }, 3000);
        });
    }
    
    // Auto-fill sample data for demonstration
    const fillSampleData = () => {
        const sampleData = {
            'year': 2023,
            'month': 12,
            'day': 1,
            'hour': 12,
            'clrsky_sfc_sw_dwn': 500.0,
            'allsky_sfc_sw_dwn': 450.0,
            'allsky_kt': 0.6,
            'allsky_srf_alb': 0.2,
            'qv2m': 8.5,
            't2m': 25.0,
            'ws10m': 2.5
        };
        
        Object.keys(sampleData).forEach(key => {
            const element = document.getElementById(key);
            if (element) {
                element.value = sampleData[key];
            }
        });
    };
    
    // Add sample data button
    const addSampleDataButton = () => {
        const form = document.getElementById('predictionForm');
        if (form) {
            const sampleBtn = document.createElement('button');
            sampleBtn.type = 'button';
            sampleBtn.className = 'btn btn-outline-secondary me-2';
            sampleBtn.innerHTML = '<i class="fas fa-flask me-1"></i>Fill Sample Data';
            sampleBtn.onclick = fillSampleData;
            
            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.parentNode.insertBefore(sampleBtn, submitBtn);
        }
    };
    
    // Initialize sample data button
    addSampleDataButton();
    
    // Form validation
    const validateForm = () => {
        const requiredFields = form.querySelectorAll('[required]');
        let isValid = true;
        
        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                field.classList.add('is-invalid');
                isValid = false;
            } else {
                field.classList.remove('is-invalid');
            }
        });
        
        // Validate numeric ranges
        const hour = document.getElementById('hour');
        if (hour && (hour.value < 0 || hour.value > 23)) {
            hour.classList.add('is-invalid');
            isValid = false;
        }
        
        const day = document.getElementById('day');
        if (day && (day.value < 1 || day.value > 31)) {
            day.classList.add('is-invalid');
            isValid = false;
        }
        
        const allsky_kt = document.getElementById('allsky_kt');
        if (allsky_kt && (allsky_kt.value < 0 || allsky_kt.value > 1)) {
            allsky_kt.classList.add('is-invalid');
            isValid = false;
        }
        
        const allsky_srf_alb = document.getElementById('allsky_srf_alb');
        if (allsky_srf_alb && (allsky_srf_alb.value < 0 || allsky_srf_alb.value > 1)) {
            allsky_srf_alb.classList.add('is-invalid');
            isValid = false;
        }
        
        return isValid;
    };
    
    // Add validation on form submit
    if (form) {
        form.addEventListener('submit', function(e) {
            if (!validateForm()) {
                e.preventDefault();
                showAlert('Please fill in all required fields with valid values.', 'danger');
            }
        });
    }
    
    // Real-time validation
    const inputs = document.querySelectorAll('input, select');
    inputs.forEach(input => {
        input.addEventListener('blur', function() {
            if (this.hasAttribute('required') && !this.value.trim()) {
                this.classList.add('is-invalid');
            } else {
                this.classList.remove('is-invalid');
            }
        });
        
        input.addEventListener('input', function() {
            this.classList.remove('is-invalid');
        });
    });
    
    // Show alert function
    function showAlert(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        const container = document.querySelector('.container');
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
    
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add animation to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe all cards
    document.querySelectorAll('.card').forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
    });
    
    // Add tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // API call function for AJAX predictions
    window.predictTiltAngle = async function(data) {
        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            
            return await response.json();
        } catch (error) {
            console.error('Error:', error);
            throw error;
        }
    };
    
    // Add copy to clipboard functionality for results
    window.copyToClipboard = function(text) {
        navigator.clipboard.writeText(text).then(function() {
            showAlert('Copied to clipboard!', 'success');
        }, function(err) {
            console.error('Could not copy text: ', err);
            showAlert('Failed to copy to clipboard', 'danger');
        });
    };
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl+Enter to submit form
        if (e.ctrlKey && e.key === 'Enter') {
            const form = document.getElementById('predictionForm');
            if (form) {
                form.submit();
            }
        }
        
        // Escape to clear form
        if (e.key === 'Escape') {
            const form = document.getElementById('predictionForm');
            if (form) {
                form.reset();
                showAlert('Form cleared', 'info');
            }
        }
    });
    
    // Add form auto-save functionality
    const formData = JSON.parse(localStorage.getItem('solarFormData') || '{}');
    Object.keys(formData).forEach(key => {
        const element = document.getElementById(key);
        if (element && formData[key]) {
            element.value = formData[key];
        }
    });
    
    // Save form data on input change
    if (form) {
        form.addEventListener('input', function() {
            const formData = new FormData(form);
            const data = {};
            for (let [key, value] of formData.entries()) {
                data[key] = value;
            }
            localStorage.setItem('solarFormData', JSON.stringify(data));
        });
    }
    
    console.log('Solar Panel Tilt Angle Prediction App initialized successfully!');
});
