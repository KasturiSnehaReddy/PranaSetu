const express = require("express");
const router = express.Router();
const Patient = require("../models/Patient");
const User = require("../models/User");
const { protect } = require("../middleware/auth");

// @route   GET /api/patient/all
// @desc    Get all patients for logged-in doctor
// @access  Private
router.get("/all", protect, async (req, res) => {
  try {
    const patients = await Patient.find({ doctorId: req.user.id }).sort({
      updatedAt: -1,
    });

    res.status(200).json({
      success: true,
      data: {
        patients,
        count: patients.length,
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error fetching patients",
      error: error.message,
    });
  }
});

// @route   GET /api/patient/:id
// @desc    Get single patient details
// @access  Private
router.get("/:id", protect, async (req, res) => {
  try {
    const patient = await Patient.findOne({
      _id: req.params.id,
      doctorId: req.user.id,
    });

    if (!patient) {
      return res.status(404).json({
        success: false,
        message: "Patient not found",
      });
    }

    res.status(200).json({
      success: true,
      data: { patient },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error fetching patient",
      error: error.message,
    });
  }
});

// @route   POST /api/patient/create
// @desc    Add new patient
// @access  Private
router.post("/create", protect, async (req, res) => {
  try {
    const { name, email, age, gender, phone, notes } = req.body;

    if (!name) {
      return res.status(400).json({
        success: false,
        message: "Patient name is required",
      });
    }

    const patient = await Patient.create({
      name,
      email: email || "",
      age: age || null,
      gender: gender || "prefer not to say",
      phone: phone || "",
      notes: notes || "",
      doctorId: req.user.id,
    });

    res.status(201).json({
      success: true,
      message: "Patient added successfully",
      data: { patient },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error creating patient",
      error: error.message,
    });
  }
});

// @route   PUT /api/patient/update/:id
// @desc    Update patient details
// @access  Private
router.put("/update/:id", protect, async (req, res) => {
  try {
    const { name, email, age, gender, phone, notes } = req.body;

    const patient = await Patient.findOne({
      _id: req.params.id,
      doctorId: req.user.id,
    });

    if (!patient) {
      return res.status(404).json({
        success: false,
        message: "Patient not found",
      });
    }

    patient.name = name || patient.name;
    patient.email = email !== undefined ? email : patient.email;
    patient.age = age !== undefined ? age : patient.age;
    patient.gender = gender || patient.gender;
    patient.phone = phone !== undefined ? phone : patient.phone;
    patient.notes = notes !== undefined ? notes : patient.notes;

    await patient.save();

    res.status(200).json({
      success: true,
      message: "Patient updated successfully",
      data: { patient },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error updating patient",
      error: error.message,
    });
  }
});

// @route   DELETE /api/patient/delete/:id
// @desc    Delete patient
// @access  Private
router.delete("/delete/:id", protect, async (req, res) => {
  try {
    const patient = await Patient.findOne({
      _id: req.params.id,
      doctorId: req.user.id,
    });

    if (!patient) {
      return res.status(404).json({
        success: false,
        message: "Patient not found",
      });
    }

    await patient.deleteOne();

    res.status(200).json({
      success: true,
      message: "Patient deleted successfully",
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error deleting patient",
      error: error.message,
    });
  }
});

// @route   POST /api/patient/:id/analysis
// @desc    Add analysis for patient
// @access  Private
router.post("/:id/analysis", protect, async (req, res) => {
  try {
    const {
      type,
      inputText,
      imagePath,
      imageData,
      riskScore,
      result,
      details,
    } = req.body;

    const patient = await Patient.findOne({
      _id: req.params.id,
      doctorId: req.user.id,
    });

    if (!patient) {
      return res.status(404).json({
        success: false,
        message: "Patient not found",
      });
    }

    // Check if doctor has credits
    const doctor = await User.findById(req.user.id);
    if (doctor.credits < 0.04) {
      return res.status(400).json({
        success: false,
        message: "Insufficient credits",
      });
    }

    // Add analysis to patient
    patient.analyses.push({
      type,
      inputText: inputText || "",
      imagePath: imagePath || "",
      imageData: imageData || "",
      riskScore: riskScore || 0,
      result: result || "",
      details: details || "",
      timestamp: new Date(),
    });

    await patient.save();

    // Deduct credit from doctor
    await doctor.deductCredits(
      0.04,
      `${type}_analysis`,
      `Analysis for patient: ${patient.name}`
    );

    res.status(200).json({
      success: true,
      message: "Analysis added successfully",
      data: {
        patient,
        remainingCredits: doctor.credits - 0.04,
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error adding analysis",
      error: error.message,
    });
  }
});

// @route   DELETE /api/patient/:patientId/analysis/:analysisId
// @desc    Delete specific analysis
// @access  Private
router.delete("/:patientId/analysis/:analysisId", protect, async (req, res) => {
  try {
    const patient = await Patient.findOne({
      _id: req.params.patientId,
      doctorId: req.user.id,
    });

    if (!patient) {
      return res.status(404).json({
        success: false,
        message: "Patient not found",
      });
    }

    patient.analyses = patient.analyses.filter(
      (a) => a._id.toString() !== req.params.analysisId
    );

    await patient.save();

    res.status(200).json({
      success: true,
      message: "Analysis deleted successfully",
      data: { patient },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error deleting analysis",
      error: error.message,
    });
  }
});

module.exports = router;
