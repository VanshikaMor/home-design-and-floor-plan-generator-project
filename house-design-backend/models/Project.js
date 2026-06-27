const mongoose = require("mongoose");

const furnitureSchema = new mongoose.Schema(
  {
    name: String,
    quantity: Number,
    position: {
      x: Number,
      y: Number
    }
  },
  { _id: false }
);

const roomSchema = new mongoose.Schema(
  {
    roomName: {
      type: String,
      required: true
    },
    length: {
      type: Number,
      required: true
    },
    width: {
      type: Number,
      required: true
    },
    area: {
      type: Number
    },
    furniture: [furnitureSchema]
  },
  { _id: false }
);

const projectSchema = new mongoose.Schema(
  {
    projectName: {
      type: String,
      required: true
    },
    houseType: {
      type: String,
      required: true
    },
    totalArea: {
      type: Number,
      required: true
    },
    floors: {
      type: Number,
      required: true
    },
    rooms: [roomSchema],
    estimatedCost: {
      type: Number,
      default: 0
    },
    floorPlanType: {
      type: String,
      default: "2D"
    },
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "User",
      required: true
    }
  },
  {
    timestamps: true
  }
);

module.exports = mongoose.model("Project", projectSchema);