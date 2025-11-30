const mongoose = require("mongoose");
const bcrypt = require("bcryptjs");

const userSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, "Please provide a name"],
      trim: true,
      maxlength: [50, "Name cannot be more than 50 characters"],
    },
    email: {
      type: String,
      required: [true, "Please provide an email"],
      unique: true,
      lowercase: true,
      trim: true,
      match: [
        /^\w+([\.-]?\w+)*@\w+([\.-]?\w+)*(\.\w{2,3})+$/,
        "Please provide a valid email",
      ],
    },
    password: {
      type: String,
      required: [true, "Please provide a password"],
      minlength: [8, "Password must be at least 8 characters"],
      select: false,
    },
    credits: {
      type: Number,
      default: 4,
      min: [0, "Credits cannot be negative"],
    },
    role: {
      type: String,
      enum: ["user", "admin"],
      default: "user",
    },
    isActive: {
      type: Boolean,
      default: true,
    },
    lastLogin: {
      type: Date,
    },
    usageHistory: [
      {
        action: {
          type: String,
          required: true,
        },
        creditsUsed: {
          type: Number,
          default: 1,
        },
        timestamp: {
          type: Date,
          default: Date.now,
        },
        details: {
          type: String,
        },
      },
    ],
  },
  {
    timestamps: true,
  }
);

// Hash password before saving
userSchema.pre("save", async function (next) {
  if (!this.isModified("password")) {
    return next();
  }

  const salt = await bcrypt.genSalt(10);
  this.password = await bcrypt.hash(this.password, salt);
  next();
});

// Method to compare password
userSchema.methods.comparePassword = async function (enteredPassword) {
  return await bcrypt.compare(enteredPassword, this.password);
};

// Method to deduct credits
userSchema.methods.deductCredits = async function (
  amount = 1,
  action = "analysis",
  details = ""
) {
  if (this.credits < amount) {
    throw new Error("Insufficient credits");
  }

  this.credits -= amount;
  this.usageHistory.push({
    action,
    creditsUsed: amount,
    details,
  });

  await this.save();
  return this.credits;
};

// Method to add credits
userSchema.methods.addCredits = async function (amount = 1) {
  this.credits += amount;
  await this.save();
  return this.credits;
};

module.exports = mongoose.model("User", userSchema);
