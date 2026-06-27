const Project = require("../models/Project");

// Cost per square foot
const COST_PER_SQFT = 1800;

// Calculate total room area
const calculateRoomArea = (length, width) => {
  return length * width;
};

// Calculate estimated construction cost
const calculateEstimatedCost = (totalArea) => {
  return totalArea * COST_PER_SQFT;
};

// Create Project
const createProject = async (req, res) => {
  try {
    const {
      projectName,
      houseType,
      totalArea,
      floors,
      rooms,
      floorPlanType
    } = req.body;

    const updatedRooms = rooms.map((room) => ({
      ...room,
      area: calculateRoomArea(room.length, room.width)
    }));

    const estimatedCost = calculateEstimatedCost(totalArea);

    const project = await Project.create({
      projectName,
      houseType,
      totalArea,
      floors,
      rooms: updatedRooms,
      estimatedCost,
      floorPlanType,
      user: req.user._id
    });

    res.status(201).json({
      message: "House project created successfully",
      project
    });
  } catch (error) {
    res.status(500).json({
      message: "Failed to create project",
      error: error.message
    });
  }
};

// Get All Projects of Logged-in User
const getProjects = async (req, res) => {
  try {
    const projects = await Project.find({ user: req.user._id }).sort({
      createdAt: -1
    });

    res.status(200).json(projects);
  } catch (error) {
    res.status(500).json({
      message: "Failed to fetch projects",
      error: error.message
    });
  }
};

// Get Single Project
const getProjectById = async (req, res) => {
  try {
    const project = await Project.findOne({
      _id: req.params.id,
      user: req.user._id
    });

    if (!project) {
      return res.status(404).json({
        message: "Project not found"
      });
    }

    res.status(200).json(project);
  } catch (error) {
    res.status(500).json({
      message: "Failed to fetch project",
      error: error.message
    });
  }
};

// Update Project
const updateProject = async (req, res) => {
  try {
    const project = await Project.findOne({
      _id: req.params.id,
      user: req.user._id
    });

    if (!project) {
      return res.status(404).json({
        message: "Project not found"
      });
    }

    const {
      projectName,
      houseType,
      totalArea,
      floors,
      rooms,
      floorPlanType
    } = req.body;

    if (rooms) {
      project.rooms = rooms.map((room) => ({
        ...room,
        area: calculateRoomArea(room.length, room.width)
      }));
    }

    if (projectName) project.projectName = projectName;
    if (houseType) project.houseType = houseType;
    if (totalArea) {
      project.totalArea = totalArea;
      project.estimatedCost = calculateEstimatedCost(totalArea);
    }
    if (floors) project.floors = floors;
    if (floorPlanType) project.floorPlanType = floorPlanType;

    const updatedProject = await project.save();

    res.status(200).json({
      message: "Project updated successfully",
      project: updatedProject
    });
  } catch (error) {
    res.status(500).json({
      message: "Failed to update project",
      error: error.message
    });
  }
};

// Delete Project
const deleteProject = async (req, res) => {
  try {
    const project = await Project.findOneAndDelete({
      _id: req.params.id,
      user: req.user._id
    });

    if (!project) {
      return res.status(404).json({
        message: "Project not found"
      });
    }

    res.status(200).json({
      message: "Project deleted successfully"
    });
  } catch (error) {
    res.status(500).json({
      message: "Failed to delete project",
      error: error.message
    });
  }
};

module.exports = {
  createProject,
  getProjects,
  getProjectById,
  updateProject,
  deleteProject
};