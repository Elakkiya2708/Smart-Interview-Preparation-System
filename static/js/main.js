document.addEventListener("DOMContentLoaded", function() {
    // 1. GET CURRENT USER
    const currentUserEmail = localStorage.getItem('loggedUserEmail') || "guest";
    const storageKey = "resumeData_" + currentUserEmail;

    console.log("Active Session:", currentUserEmail);
    // Debugging alert (itha neenga appram remove pannidalam)
    alert("Welcome " + currentUserEmail);

    const inputs = {
        'fullName': 'previewName',
        'professionalSummary': 'previewSummary',
        'email': 'previewEmail',
        'phone': 'previewPhone'
    };

    // 2. DATA LOADING & RESET LOGIC
    function loadSavedData() {
        const savedData = JSON.parse(localStorage.getItem(storageKey));
        
        // MUKKIYAM: First field-la irukura ellathaiyum clear pannanum
        // Illana palaya user data preview-la appadiye nikkum
        Object.keys(inputs).forEach(id => {
            const inputEl = document.getElementsByName(id)[0] || document.getElementById(id);
            const previewEl = document.getElementById(inputs[id]);
            
            if (inputEl) inputEl.value = ""; // Clear Input
            if (previewEl) previewEl.innerText = "Your Detail"; // Reset Preview
        });

        // Ippo antha user-oda data iruntha mattum fill pannanum
        if (savedData) {
            Object.keys(inputs).forEach(id => {
                const inputEl = document.getElementsByName(id)[0] || document.getElementById(id);
                const previewEl = document.getElementById(inputs[id]);
                
                if (inputEl && savedData[id]) {
                    inputEl.value = savedData[id];
                    if (previewEl) previewEl.innerText = savedData[id];
                }
            });
            
            if (savedData.selectedTemplate) {
                applyTemplate(savedData.selectedTemplate);
            }
        }
    }

    // 3. LIVE SYNC & AUTO-SAVE
    Object.keys(inputs).forEach(id => {
        const inputEl = document.getElementsByName(id)[0] || document.getElementById(id);
        
        if (inputEl) {
            inputEl.addEventListener('input', function() {
                const previewEl = document.getElementById(inputs[id]);
                if (previewEl) {
                    previewEl.innerText = this.value || "Your Detail";
                }

                // Antha specific user storage-la mattum save aagum
                let currentData = JSON.parse(localStorage.getItem(storageKey)) || {};
                currentData[id] = this.value;
                localStorage.setItem(storageKey, JSON.stringify(currentData));
            });
        }
    });

    // 4. TEMPLATES LOGIC
    const templates = {
        modern: {
            container: "bg-white border-t-[12px] border-blue-600 p-10 shadow-xl",
            name: "text-5xl font-black text-slate-800 uppercase tracking-tighter",
            accent: "text-blue-600 font-bold"
        },
        minimalist: {
            container: "bg-slate-50 border border-slate-200 p-10 shadow-none",
            name: "text-4xl font-light text-slate-700 italic",
            accent: "text-slate-500 font-medium"
        },
        creative: {
            container: "bg-slate-900 text-white p-10 shadow-2xl",
            name: "text-6xl font-black text-blue-400 uppercase",
            accent: "text-blue-300 font-bold"
        }
    };

    window.applyTemplate = function(style) {
        const preview = document.getElementById('resumePreview'); 
        const nameText = document.getElementById('previewName');
        const roleText = document.getElementById('previewRole');
        
        if (!preview || !templates[style]) return;

        preview.className = `transition-all duration-500 rounded-2xl min-h-[600px] ${templates[style].container}`;
        if (nameText) nameText.className = templates[style].name;
        if (roleText) roleText.className = templates[style].accent;

        let currentData = JSON.parse(localStorage.getItem(storageKey)) || {};
        currentData['selectedTemplate'] = style;
        localStorage.setItem(storageKey, JSON.stringify(currentData));
    };

    // 5. LOGOUT (Very Important for switching users)
    window.handleLogout = function() {
        // loggedUserEmail-ah mattum clear panna pothum
        localStorage.removeItem('loggedUserEmail');
        window.location.href = "/login"; // Or your login URL
    };

    // Run on load
    loadSavedData();
});