import { ContributeVibeRequest } from "@/types/Vibe";
import { contributeVibeToCommunity } from "./communityVibes";

// Hardcoded vibe templates for now - will be replaced by AI later
const VIBE_TEMPLATES = [
  {
    name: "Cozy Intimate Gathering",
    description: "A warm and intimate atmosphere perfect for close friends and family",
    tags: ["cozy", "intimate", "warm", "personal"],
    mood: "Intimate",
    formality: "casual" as const
  },
  {
    name: "Elegant Celebration",
    description: "Sophisticated and refined atmosphere for special occasions",
    tags: ["elegant", "sophisticated", "refined", "luxury"],
    mood: "Elegant",
    formality: "formal" as const
  },
  {
    name: "Vibrant Party Atmosphere",
    description: "Energetic and lively setting for fun celebrations",
    tags: ["vibrant", "energetic", "fun", "lively"],
    mood: "Energetic",
    formality: "casual" as const
  },
  {
    name: "Natural Outdoor Gathering",
    description: "Fresh and natural atmosphere with outdoor elements",
    tags: ["natural", "outdoor", "fresh", "organic"],
    mood: "Serene",
    formality: "semi-formal" as const
  },
  {
    name: "Modern Minimalist",
    description: "Clean and contemporary design with minimalist aesthetics",
    tags: ["modern", "minimalist", "clean", "contemporary"],
    mood: "Sophisticated",
    formality: "semi-formal" as const
  }
];

export async function autoSaveVibeToCommunity(
  eventId: string, 
  images: string[]
): Promise<string> {
  try {
    // For now, randomly select a vibe template
    // Later, this will be replaced with AI analysis of the images
    const randomTemplate = VIBE_TEMPLATES[Math.floor(Math.random() * VIBE_TEMPLATES.length)];
    
    const autoContribution: ContributeVibeRequest = {
      eventId,
      images,
      vibeName: randomTemplate.name,
      description: randomTemplate.description,
      tags: randomTemplate.tags,
      mood: randomTemplate.mood,
      formality: randomTemplate.formality,
      isPublic: true
    };

    const result = await contributeVibeToCommunity(autoContribution);
    console.log("Vibe auto-saved successfully:", result.id);
    return result.id;
  } catch (error) {
    console.error("Error auto-saving vibe:", error);
    throw error;
  }
}

// Future function for AI analysis (placeholder)
export async function analyzeImagesWithAI(images: string[]): Promise<{
  name: string;
  description: string;
  tags: string[];
  mood: string;
  formality: "casual" | "semi-formal" | "formal";
}> {
  // TODO: Integrate with AI service to analyze images
  // For now, return a random template
  const randomTemplate = VIBE_TEMPLATES[Math.floor(Math.random() * VIBE_TEMPLATES.length)];
  
  return {
    name: randomTemplate.name,
    description: randomTemplate.description,
    tags: randomTemplate.tags,
    mood: randomTemplate.mood,
    formality: randomTemplate.formality
  };
} 