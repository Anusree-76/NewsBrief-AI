
// Get HTML elements
const articleInput = document.getElementById("articleInput");
const inputLanguage = document.getElementById("inputLanguage");

const summaryLength = document.getElementById("summaryLength");
const summarizeBtn = document.getElementById("summarizeBtn");
const summaryOutput = document.getElementById("summaryOutput");
const summaryMessage = document.getElementById("summaryMessage");

const copyBtn = document.getElementById("copyBtn");
const downloadBtn = document.getElementById("downloadBtn");

const generatedInput = document.getElementById("generatedInput");
const referenceInput = document.getElementById("referenceInput");
const evaluateBtn = document.getElementById("evaluateBtn");
const evaluationMessage = document.getElementById("evaluationMessage");
const scoresOutput = document.getElementById("scoresOutput");
// Restore previously generated summary
const savedSummary = localStorage.getItem("newsBriefSummary");

if (savedSummary) {
    summaryOutput.textContent = savedSummary;
    generatedInput.value = savedSummary;
}


// 1. Generate Summary
summarizeBtn.addEventListener("click", async () => {

    const article = articleInput.value.trim();
    const length = summaryLength.value;
    const sourceLanguage = inputLanguage.value;
    

summaryMessage.textContent = "";

    if (!article) {
        summaryMessage.textContent = "Please enter a news article.";
        return;
    }

    summarizeBtn.disabled = true;
    summarizeBtn.textContent = "Generating...";

    try {

        const response = await fetch("/summarize", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
    article: article,
    summary_length: length,
    input_language: sourceLanguage
})
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to generate summary.");
        }

        summaryOutput.textContent = data.summary;
        localStorage.setItem("newsBriefSummary", data.summary);
        // Automatically copy generated summary to evaluator input
        generatedInput.value = data.summary;

        summaryMessage.style.color = "green";
        summaryMessage.textContent =
            "Summary generated successfully!";

    } catch (error) {

        summaryMessage.style.color = "red";
        summaryMessage.textContent = error.message;

    } finally {

        summarizeBtn.disabled = false;
        summarizeBtn.textContent = "Generate Summary";

    }

});


// 2. Copy Summary
copyBtn.addEventListener("click", async () => {

    const summary = summaryOutput.textContent.trim();

    if (!summary || summary === "Your summary will appear here...") {
        summaryMessage.textContent = "Generate a summary first.";
        return;
    }

    try {
        await navigator.clipboard.writeText(summary);
        summaryMessage.style.color = "green";
        summaryMessage.textContent = "Summary copied successfully!";
    } catch (error) {
        summaryMessage.style.color = "red";
        summaryMessage.textContent = "Unable to copy summary.";
    }

});


// 3. Download Summary
downloadBtn.addEventListener("click", () => {

    const summary = summaryOutput.textContent.trim();

    if (!summary || summary === "Your summary will appear here...") {
        summaryMessage.textContent = "Generate a summary first.";
        return;
    }

    const blob = new Blob([summary], {
        type: "text/plain;charset=utf-8"
    });

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = url;
    link.download = "NewsBrief-Summary.txt";

    link.click();

    URL.revokeObjectURL(url);

});


// 4. ROUGE Evaluation
evaluateBtn.addEventListener("click", async () => {

    const generatedSummary = generatedInput.value.trim();
    const referenceSummary = referenceInput.value.trim();

    evaluationMessage.textContent = "";
    scoresOutput.innerHTML = "";

    if (!generatedSummary || !referenceSummary) {
        evaluationMessage.textContent =
            "Please enter both generated and reference summaries.";
        return;
    }

    evaluateBtn.disabled = true;
    evaluateBtn.textContent = "Evaluating...";

    try {

        const response = await fetch("/evaluate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                generated_summary: generatedSummary,
                reference_summary: referenceSummary
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Evaluation failed.");
        }

        const scores = data.scores;

        for (const metric in scores) {

            const values = scores[metric];

            const card = document.createElement("div");
            card.className = "score-card";

            const heading = document.createElement("h3");
            heading.textContent = metric;

            const precision = document.createElement("p");
            precision.textContent =
                "Precision: " + values.precision;

            const recall = document.createElement("p");
            recall.textContent =
                "Recall: " + values.recall;

            const f1 = document.createElement("p");
            f1.textContent =
                "F1 Score: " + values.f1_score;

            card.append(heading, precision, recall, f1);
            scoresOutput.appendChild(card);

        }

        evaluationMessage.style.color = "green";
        evaluationMessage.textContent =
            "ROUGE evaluation completed successfully!";

    } catch (error) {

        evaluationMessage.style.color = "red";
        evaluationMessage.textContent = error.message;

    } finally {

        evaluateBtn.disabled = false;
        evaluateBtn.textContent = "Evaluate Summary";

    }

});
