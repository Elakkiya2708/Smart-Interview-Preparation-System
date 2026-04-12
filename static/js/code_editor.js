async function runCode() {
    const codeArea = document.getElementById('editor');
    const code = codeArea.value || codeArea.innerText; 
    const language = document.getElementById('language-select').value.toLowerCase();
    const terminal = document.getElementById('output-terminal');

    terminal.innerText = "Running...";

    // JAVASCRIPT AH BROWSER-LAYE RUN PANNALAM (NO API NEEDED)
    if (language === 'javascript') {
        try {
            // Console.log-ah intercept panna logic
            let output = "";
            const originalLog = console.log;
            console.log = (msg) => { output += msg + "\n"; };
            
            eval(code); // Code-ah execute pannum
            
            console.log = originalLog;
            terminal.innerText = output || "Code executed (no console output).";
        } catch (err) {
            terminal.innerText = "JS Error: " + err;
        }
        return;
    }

    // OTHER LANGUAGES (PYTHON) GO TO BACKEND
    try {
        const response = await fetch('/run_code', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code: code, language: language })
        });
        const data = await response.json();
        terminal.innerText = data.output;
    } catch (err) {
        terminal.innerText = "Connection Error: Backend server is not responding.";
    }
}