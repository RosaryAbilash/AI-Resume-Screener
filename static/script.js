async function analyze() {
    let jd = document.getElementById("jd").value;
    let fileInput = document.getElementById("file");

    let formData = new FormData();
    formData.append("jd", jd);
    formData.append("file", fileInput.files[0]);

    let response = await fetch("/analyze", {
        method: "POST",
        body: formData
    });

    let data = await response.json();

    document.getElementById("output").classList.remove("hidden");

    document.getElementById("manual_decision").innerText = data.manual.decision;
    document.getElementById("manual_score").innerText = data.manual.score;

    document.getElementById("llm_decision").innerText = data.llm.LLM_decision;
    document.getElementById("llm_score").innerText = data.llm.LLM_Score;
    document.getElementById("llm_reason").innerText = data.llm.reason;
    

}

