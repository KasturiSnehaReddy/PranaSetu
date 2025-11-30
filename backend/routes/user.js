const express = require("express");
const router = express.Router();
const User = require("../models/User");
const { protect } = require("../middleware/auth");

// @route   GET /api/user/profile
// @desc    Get user profile
// @access  Private
router.get("/profile", protect, async (req, res) => {
  try {
    const user = await User.findById(req.user.id);

    res.status(200).json({
      success: true,
      data: {
        user: {
          id: user._id,
          name: user.name,
          email: user.email,
          credits: user.credits,
          role: user.role,
          createdAt: user.createdAt,
          lastLogin: user.lastLogin,
        },
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error fetching profile",
      error: error.message,
    });
  }
});

// @route   GET /api/user/credits
// @desc    Get user credits
// @access  Private
router.get("/credits", protect, async (req, res) => {
  try {
    const user = await User.findById(req.user.id);

    res.status(200).json({
      success: true,
      data: {
        credits: user.credits,
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error fetching credits",
      error: error.message,
    });
  }
});

// @route   POST /api/user/use-credit
// @desc    Use a credit for analysis
// @access  Private
router.post("/use-credit", protect, async (req, res) => {
  try {
    const { action = "analysis", details = "" } = req.body;
    const user = await User.findById(req.user.id);

    if (user.credits < 1) {
      return res.status(400).json({
        success: false,
        message:
          "Insufficient credits. Please purchase more credits to continue.",
      });
    }

    const remainingCredits = await user.deductCredits(1, action, details);

    res.status(200).json({
      success: true,
      message: "Credit used successfully",
      data: {
        remainingCredits,
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: error.message || "Error using credit",
      error: error.message,
    });
  }
});

// @route   GET /api/user/usage-history
// @desc    Get usage history
// @access  Private
router.get("/usage-history", protect, async (req, res) => {
  try {
    const user = await User.findById(req.user.id);

    res.status(200).json({
      success: true,
      data: {
        usageHistory: user.usageHistory.reverse(), // Most recent first
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error fetching usage history",
      error: error.message,
    });
  }
});

// @route   POST /api/user/add-credits
// @desc    Add credits (admin or payment system)
// @access  Private
router.post("/add-credits", protect, async (req, res) => {
  try {
    const { amount } = req.body;

    if (!amount || amount <= 0) {
      return res.status(400).json({
        success: false,
        message: "Invalid credit amount",
      });
    }

    const user = await User.findById(req.user.id);
    const newCredits = await user.addCredits(amount);

    res.status(200).json({
      success: true,
      message: `${amount} credits added successfully`,
      data: {
        credits: newCredits,
      },
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: "Error adding credits",
      error: error.message,
    });
  }
});

module.exports = router;
