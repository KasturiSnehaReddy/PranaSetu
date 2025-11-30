const express = require("express");
const router = express.Router();
const { protect } = require("../middleware/auth");
const { spawn } = require("child_process");
const path = require("path");

// @route   POST /api/analysis/psychology-help
// @desc    Get psychology help based on risk score and user text
// @access  Private
router.post("/psychology-help", protect, async (req, res) => {
  try {
    const { text, riskScore } = req.body;

    if (!text || text.trim() === "") {
      return res.status(400).json({
        success: false,
        message: "Text input is required",
      });
    }

    if (riskScore === undefined || riskScore === null) {
      return res.status(400).json({
        success: false,
        message: "Risk score is required",
      });
    }

    // Prepare prompt for psychology helper
    const riskLevel =
      riskScore > 0.7 ? "HIGH" : riskScore > 0.4 ? "MEDIUM" : "LOW";

    const prompt = `You are an AI clinical assistant helping a mental health professional analyze their patient's condition. A patient's mental health risk assessment shows a ${riskLevel} risk level (score: ${riskScore.toFixed(
      2
    )} out of 1.0).

Patient's input: "${text}"

As a clinical support tool for the doctor, provide:
1. Clinical Assessment Summary: Key psychological indicators and patterns observed in the patient's text
2. Risk Analysis: Detailed explanation of why this risk level was assigned and what specific factors contribute to it
3. Diagnostic Considerations: Potential mental health conditions or concerns to evaluate (DSM-5 considerations if applicable)
4. Treatment Recommendations: Evidence-based therapeutic approaches or interventions the doctor should consider
5. Patient Management Strategy: How the doctor should approach conversations and ongoing care
6. Red Flags & Monitoring: Specific warning signs to watch for and monitoring recommendations
7. ${
      riskLevel === "HIGH"
        ? "URGENT: Recommend immediate intervention, crisis assessment protocol, and potential hospitalization evaluation. Safety planning is critical."
        : riskLevel === "MEDIUM"
        ? "Recommend regular therapy sessions, possible medication evaluation, and close monitoring with follow-up within 1-2 weeks."
        : "Suggest preventive care, psychoeducation, and routine check-ins. Monitor for escalation."
    }

Provide this analysis in a professional, clinical tone suitable for a healthcare provider. Focus on actionable insights that will help the doctor provide better care. Limit response to 300-350 words.`;

    // Call Python script with Gemini API
    const pythonScript = path.join(__dirname, "../genai_helper.py");
    const pythonProcess = spawn("python", [pythonScript, prompt]);

    let responseText = "";
    let errorText = "";

    pythonProcess.stdout.on("data", (data) => {
      responseText += data.toString();
    });

    pythonProcess.stderr.on("data", (data) => {
      errorText += data.toString();
    });

    pythonProcess.on("close", (code) => {
      if (code !== 0) {
        console.error("Python script error:", errorText);
        return res.status(500).json({
          success: false,
          message: "Failed to generate psychology analysis",
          error: errorText,
        });
      }

      res.status(200).json({
        success: true,
        data: {
          analysis: responseText.trim(),
          riskLevel,
          riskScore,
        },
      });
    });
  } catch (error) {
    console.error("Psychology help error:", error);
    res.status(500).json({
      success: false,
      message: "Error generating psychology analysis",
      error: error.message,
    });
  }
});

module.exports = router;
