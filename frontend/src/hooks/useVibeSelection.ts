import { useState, useEffect, useCallback } from 'react';
import { 
  PredefinedVibe, 
  VibeSelection, 
  VibeSuggestion, 
  ImageUpload 
} from '@/types/Vibe';
import { getCommunityVibes } from '@/services/communityVibes';

const API_BASE_URL = 'http://127.0.0.1:8000';

// Fallback vibes when backend is not available
const getFallbackVibes = (): PredefinedVibe[] => [
  {
    id: "classic",
    name: "Classic",
    description: "Timeless elegance with traditional elements. Perfect for sophisticated and refined celebrations.",
    images: [
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+1", alt_text: "Classic wedding setting" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+2", alt_text: "Traditional decor" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+3", alt_text: "Elegant ceremony" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+4", alt_text: "Timeless design" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+5", alt_text: "Sophisticated reception" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+6", alt_text: "Traditional flowers" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+7", alt_text: "Classic cake" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+8", alt_text: "Elegant dress" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+9", alt_text: "Traditional venue" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+10", alt_text: "Classic ceremony" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+11", alt_text: "Timeless elements" },
      { url: "https://placehold.co/400x400/8B4513/FFFFFF?text=Classic+12", alt_text: "Elegant atmosphere" }
    ],
    tags: ["classic", "traditional", "elegant", "timeless", "sophisticated"],
    mood: "romantic",
    formality: "formal",
    isCommunityContributed: false
  },
  {
    id: "modern",
    name: "Modern",
    description: "Contemporary and sleek design with clean lines and minimalist aesthetics.",
    images: [
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+1", alt_text: "Modern wedding setting" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+2", alt_text: "Contemporary decor" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+3", alt_text: "Sleek ceremony" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+4", alt_text: "Clean design" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+5", alt_text: "Minimalist reception" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+6", alt_text: "Contemporary flowers" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+7", alt_text: "Modern cake" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+8", alt_text: "Sleek dress" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+9", alt_text: "Contemporary venue" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+10", alt_text: "Modern ceremony" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+11", alt_text: "Clean elements" },
      { url: "https://placehold.co/400x400/2F4F4F/FFFFFF?text=Modern+12", alt_text: "Contemporary atmosphere" }
    ],
    tags: ["modern", "contemporary", "sleek", "minimalist", "clean"],
    mood: "sophisticated",
    formality: "semi-formal",
    isCommunityContributed: false
  },
  {
    id: "rustic",
    name: "Rustic",
    description: "Natural and charming with wooden elements, vintage touches, and countryside appeal.",
    images: [
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+1", alt_text: "Rustic wedding setting" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+2", alt_text: "Wooden decor" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+3", alt_text: "Barn ceremony" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+4", alt_text: "Country design" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+5", alt_text: "Vintage reception" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+6", alt_text: "Natural flowers" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+7", alt_text: "Rustic cake" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+8", alt_text: "Country dress" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+9", alt_text: "Barn venue" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+10", alt_text: "Rustic ceremony" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+11", alt_text: "Wooden elements" },
      { url: "https://placehold.co/400x400/8B7355/FFFFFF?text=Rustic+12", alt_text: "Countryside atmosphere" }
    ],
    tags: ["rustic", "natural", "wooden", "vintage", "countryside"],
    mood: "charming",
    formality: "casual",
    isCommunityContributed: false
  },

];

export const useVibeSelection = (eventId?: string) => {
  const [vibes, setVibes] = useState<PredefinedVibe[]>([]);
  const [selectedVibe, setSelectedVibe] = useState<VibeSelection | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasVibeInMind, setHasVibeInMind] = useState<boolean | null>(null);
  const [uploadedImages, setUploadedImages] = useState<string[]>([]);
  const [vibeSuggestion, setVibeSuggestion] = useState<VibeSuggestion | null>(null);

  // Load all predefined vibes and community vibes
  const loadVibes = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      // Try to load predefined vibes from backend
      let predefinedVibes: PredefinedVibe[] = [];
      try {
        const response = await fetch(`${API_BASE_URL}/v1/vibes`);
        if (response.ok) {
          predefinedVibes = await response.json();
          console.log(`Loaded ${predefinedVibes.length} predefined vibes from backend.`);
        }
      } catch (err) {
        console.log("Could not load predefined vibes from backend, using fallback");
      }

      // Load community vibes
      let communityVibes: PredefinedVibe[] = [];
      try {
        communityVibes = await getCommunityVibes();
        console.log(`Loaded ${communityVibes.length} community vibes from backend.`);
      } catch (err) {
        console.error("Could not load community vibes from backend:", err);
      }

      // Combine predefined and community vibes
      const allVibes = [...predefinedVibes, ...communityVibes];
      console.log(`Combined vibes: ${allVibes.length} (${predefinedVibes.length} predefined + ${communityVibes.length} community)`);
      
      // If no vibes from backend, use fallback data
      if (allVibes.length === 0) {
        console.log("No vibes from backend, using fallback data");
        allVibes.push(...getFallbackVibes());
      }

      setVibes(allVibes);
      console.log("Vibes loaded successfully.");
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An error occurred';
      setError(errorMessage);
      // Use fallback vibes on error
      setVibes(getFallbackVibes());
    } finally {
      setLoading(false);
    }
  }, []);

  // Load user's vibe selection for an event
  const loadVibeSelection = async () => {
    if (!eventId) return;
    
    setLoading(true);
    setError(null);
    
    try {
      console.log("Loading vibe selection for event:", eventId);
      const response = await fetch(`${API_BASE_URL}/v1/events/${eventId}/vibe`);
      
      if (response.status === 404) {
        // No vibe selection yet, that's okay
        setSelectedVibe(null);
        return;
      }
      
      if (!response.ok) {
        throw new Error('Failed to load vibe selection');
      }
      
      const data: VibeSelection = await response.json();
      setSelectedVibe(data);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An error occurred';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // Save vibe selection
  const saveVibeSelection = async (vibeSelection: VibeSelection): Promise<boolean> => {
    if (!eventId) {
      setError('No event ID available');
      return false;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/v1/events/${eventId}/vibe`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(vibeSelection),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to save vibe selection');
      }

      setSelectedVibe(vibeSelection);
      return true;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An error occurred';
      setError(errorMessage);
      return false;
    } finally {
      setLoading(false);
    }
  };

  // Analyze uploaded images
  const analyzeImages = async (imageUrls: string[]): Promise<VibeSuggestion | null> => {
    setLoading(true);
    setError(null);

    try {
      // For now, analyze the first image
      // In real implementation, this would handle multiple images
      const imageUpload: ImageUpload = {
        image_url: imageUrls[0],
        alt_text: 'Uploaded inspiration image'
      };

      const response = await fetch(`${API_BASE_URL}/v1/analyze-images`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(imageUpload),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to analyze images');
      }

      const suggestion: VibeSuggestion = await response.json();
      setVibeSuggestion(suggestion);
      return suggestion;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An error occurred';
      setError(errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  };

  // Add uploaded image
  const addUploadedImage = (imageUrl: string) => {
    if (uploadedImages.length < 12) {
      setUploadedImages(prev => [...prev, imageUrl]);
    }
  };

  // Remove uploaded image
  const removeUploadedImage = (imageUrl: string) => {
    setUploadedImages(prev => prev.filter(url => url !== imageUrl));
  };

  // Clear uploaded images
  const clearUploadedImages = () => {
    setUploadedImages([]);
    setVibeSuggestion(null);
  };

  // Load vibes on mount
  useEffect(() => {
    loadVibes();
  }, []);

  // Load vibe selection when eventId changes
  useEffect(() => {
    if (eventId) {
      loadVibeSelection();
    }
  }, [eventId]);

  return {
    // State
    vibes,
    selectedVibe,
    loading,
    error,
    hasVibeInMind,
    uploadedImages,
    vibeSuggestion,
    
    // Actions
    setHasVibeInMind,
    setSelectedVibe,
    saveVibeSelection,
    analyzeImages,
    addUploadedImage,
    removeUploadedImage,
    clearUploadedImages,
    loadVibes,
    loadVibeSelection,
    
    // Computed
    canUploadMore: uploadedImages.length < 12,
    hasUploadedImages: uploadedImages.length > 0,
  };
}; 