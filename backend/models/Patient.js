const mongoose = require("mongoose");

const patientSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, "Please provide patient name"],
      trim: true,
    },
    email: {
      type: String,
      trim: true,
      lowercase: true,
    },
    age: {
      type: Number,
      min: 0,
    },
    gender: {
      type: String,
      enum: ["male", "female", "other", "prefer not to say"],
    },
    phone: {
      type: String,
      trim: true,
    },
    notes: {
      type: String,
      trim: true,
    },
    doctorId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "User",
      required: true,
    },
    analyses: [
      {
        type: {
          type: String,
          enum: ["text", "image", "multimodal"],
          required: true,
        },
        inputText: String,
        imagePath: String,
        imageData: String,
        riskScore: {
          type: Number,
          min: 0,
          max: 1,
        },
        result: {
          type: String,
        },
        timestamp: {
          type: Date,
          default: Date.now,
        },
        details: String,
      },
    ],
    latestRiskScore: {
      type: Number,
      default: 0,
    },
    totalAnalyses: {
      type: Number,
      default: 0,
    },
  },
  {
    timestamps: true,
  }
);

// Update counters before saving
patientSchema.pre("save", function (next) {
  this.totalAnalyses = this.analyses.length;
  if (this.analyses.length > 0) {
    this.latestRiskScore =
      this.analyses[this.analyses.length - 1].riskScore || 0;
  }
  next();
});

module.exports = mongoose.model("Patient", patientSchema);
