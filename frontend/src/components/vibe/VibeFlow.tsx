import React, { useState, useEffect } from "react";
import { VibeSelection } from "./VibeSelection";
import { PredefinedVibe } from "@/types/Vibe";
import { uploadMultipleImages } from "@/services/imageUpload";
import { useCurrentUser } from "@/hooks/useCurrentUser";
import { getPendingImagesCount } from "@/services/lazyUploadService";
import {
  updateVibeImages,
  updateSelectedVibe,
  updateLastStep,
} from "@/services/userEventService";

export type VibeStep = "combined";

interface VibeFlowProps {
  vibes: PredefinedVibe[];
  onVibeSelect: (selectedImages: string[]) => void;
  loading?: boolean;
  eventId?: string;
  preSelectedImages?: string[]; // New prop for pre-selected images
  onBack?: () => void;
}

export const VibeFlow: React.FC<VibeFlowProps> = ({
  vibes,
  onVibeSelect,
  loading = false,
  eventId,
  preSelectedImages = [],
  onBack,
}) => {
  const { user } = useCurrentUser();
  const [currentStep, setCurrentStep] = useState<VibeStep>("combined");
  const [uploadedImages, setUploadedImages] = useState<string[]>([]);
  const [pendingImagesCount, setPendingImagesCount] = useState(0);

  // Quick dev color toggle - change this to test different colors
  const progressColor = "bg-purple-600"; // Back to original purple

  const handleImageUpload = async (files: FileList) => {
    try {
      // Convert FileList to array of files
      const fileArray = Array.from(files);

      // Store files locally instead of uploading immediately
      const localImages = fileArray.map((file, index) => ({
        file,
        id: `local_${Date.now()}_${index}`,
        url: URL.createObjectURL(file), // Create local URL for preview
      }));

      // Add new images to existing ones
      setUploadedImages((prev) => [
        ...prev,
        ...localImages.map((img) => img.url),
      ]);

      // Store files in localStorage for persistence during session
      const existingFiles = JSON.parse(
        localStorage.getItem("pendingVibeImages") || "[]"
      );
      const updatedFiles = [...existingFiles, ...localImages];
      localStorage.setItem("pendingVibeImages", JSON.stringify(updatedFiles));

      console.log("Images stored locally:", localImages.length);
    } catch (error) {
      console.error("Error storing images locally:", error);
    }
  };

  useEffect(() => {
    const fetchPendingImagesCount = async () => {
      const count = await getPendingImagesCount();
      setPendingImagesCount(count);
    };

    fetchPendingImagesCount();
    const interval = setInterval(fetchPendingImagesCount, 5000); // Poll every 5 seconds
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="w-full max-w-6xl mx-auto">
      {/* Combined Vibe Selection */}
      <VibeSelection
        vibes={vibes}
        onVibeSelect={onVibeSelect}
        loading={loading}
        hasVibeInMind={null}
        uploadedImages={uploadedImages}
        preSelectedImages={preSelectedImages}
        onImageUpload={handleImageUpload}
        onBack={onBack}
        pendingImagesCount={pendingImagesCount}
      />
    </div>
  );
};
