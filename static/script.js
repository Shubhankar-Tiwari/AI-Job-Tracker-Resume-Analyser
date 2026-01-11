function analyze() {
  const resumeInput = document.getElementById("resume");
  const jdInput = document.getElementById("jd");
  const roleInput = document.getElementById("role");
  const resultBox = document.getElementById("result");

  if (!resumeInput.files.length) {
    alert("Please upload a resume first");
    return;
  }

  let f = new FormData();
  f.append("resume", resumeInput.files[0]);
  f.append("jd", jdInput.value);
  f.append("role", roleInput.value);

  fetch("/analyze", { method: "POST", body: f })
    .then(r => r.json())
    .then(d => {

      // ===== FEEDBACK =====
      let feedback = "";
      if (d.final_score >= 70) {
        feedback = "✅ Strong resume. Minor improvements needed.";
      } else if (d.final_score >= 40) {
        feedback = "⚠️ Good skills, but resume needs customization.";
      } else {
        feedback = "❌ Resume needs significant improvement.";
      }

      // ===== FAANG-STYLE SUGGESTIONS =====
      let suggestions = [];

      if (d.jd_match < 30) {
        suggestions.push("Tailor your resume keywords to match the job description more closely.");
      }
      if (!d.skills.includes("sql")) {
        suggestions.push("Add SQL / database experience (important for backend roles).");
      }
      suggestions.push("Quantify impact using numbers (e.g., improved performance by 30%).");
      suggestions.push("Focus on role-relevant projects.");

      resultBox.innerText = `
Resume Score: ${d.final_score}/100
Job Match: ${d.jd_match}%

Feedback:
${feedback}

Skills Found:
${d.skills.map(s => "- " + s).join("\n")}

FAANG-Style Suggestions:
${suggestions.map(s => "- " + s).join("\n")}
      `;
    })
    .catch(err => {
      console.error(err);
      alert("Resume analysis failed");
    });
}
function addJob() {
  const companyInput = document.getElementById("company");
  const roleInput = document.getElementById("jobRole");
  const statusInput = document.getElementById("status");
  const dateInput = document.getElementById("date");

  if (!companyInput.value || !roleInput.value) {
    alert("Please enter company and role");
    return;
  }

  fetch("/add_job", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      company: companyInput.value,
      role: roleInput.value,
      status: statusInput.value,
      date: dateInput.value
    })
  })
    .then(res => res.json())
    .then(() => {
      alert("Job saved successfully");
      location.reload(); // refresh to show in table
    })
    .catch(err => {
      console.error(err);
      alert("Failed to save job");
    });
}
