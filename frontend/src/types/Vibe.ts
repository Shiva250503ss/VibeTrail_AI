// Vibe-related types matching the backend schemas

export interface VibeImage {
  url: string;
  alt_text: string;
  description?: string;
}

export interface PredefinedVibe {
  id: string;
  name: string;
  description: string;
  images: VibeImage[];
  tags: string[];
  mood: string;
  formality: "casual" | "semi-formal" | "formal";
  isCommunityContributed?: boolean;
  contributorId?: string;
  contributorName?: string;
  createdAt?: string;
  usageCount?: number;
}

export interface VibeSelection {
  vibe_id: string;
  vibe_name: string;
  selected_images: string[];
  custom_notes?: string;
}

export interface ImageUpload {
  image_url: string;
  alt_text?: string;
}

export interface VibeSuggestion {
  suggested_vibe_id: string;
  suggested_vibe_name: string;
  confidence_score: number;
  explanation: string;
  alternative_vibes: string[];
}

// API Response types
export interface VibesResponse {
  vibes: PredefinedVibe[];
}

export interface VibeSuggestionResponse {
  suggestion: VibeSuggestion;
}

// Community vibe contribution types
export interface CommunityVibeContribution {
  id: string;
  eventId: string;
  images: string[];
  vibeName: string;
  description: string;
  tags: string[];
  mood: string;
  formality: "casual" | "semi-formal" | "formal";
  contributorId: string;
  contributorName: string;
  createdAt: string;
  isPublic: boolean;
  usageCount: number;
}

export interface ContributeVibeRequest {
  eventId: string;
  images: string[];
  vibeName: string;
  description: string;
  tags: string[];
  mood: string;
  formality: "casual" | "semi-formal" | "formal";
  isPublic: boolean;
} 

// AI Summarization types
export interface SummarizeVibeInput {
  description: string;
}

export interface SummarizeVibeOutput {
  colorScheme: string;
  themeStyle: string;
  flowers: string;
  decor: string;
  lightingAmbiance: string;
  music: string;
  overallVibe: string;
} 