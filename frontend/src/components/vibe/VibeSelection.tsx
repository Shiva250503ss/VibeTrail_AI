import React, { useState, useRef } from "react";
import { PredefinedVibe } from "@/types/Vibe";

interface VibeSelectionProps {
  vibes: PredefinedVibe[];
  onVibeSelect: (vibeSelection: any) => void;
  loading?: boolean;
  hasVibeInMind?: boolean | null;
  uploadedImages?: string[];
  preSelectedImages?: string[]; // New prop for pre-selected images
  onBack?: () => void;
  onImageUpload?: (files: FileList) => void;
  pendingImagesCount?: number; // New prop for pending images count
}

export const VibeSelection: React.FC<VibeSelectionProps> = ({
  vibes,
  onVibeSelect,
  loading = false,
  hasVibeInMind = false,
  uploadedImages = [],
  preSelectedImages = [],
  onBack,
  onImageUpload,
  pendingImagesCount = 0,
}) => {
  const [selectedVibe, setSelectedVibe] = useState<PredefinedVibe | null>(null);
  const [currentVibeIndex, setCurrentVibeIndex] = useState(0);
  const [isDragging, setIsDragging] = useState(false);
  const carouselRef = useRef<HTMLDivElement>(null);

  // Auto-select vibe if pre-selected images are provided
  React.useEffect(() => {
    if (preSelectedImages.length > 0 && vibes.length > 0) {
      // Find the vibe that matches the pre-selected images
      const matchingVibe = vibes.find((vibe) => {
        const vibeImageUrls = vibe.images.map((img) => img.url);
        return preSelectedImages.every((imgUrl) =>
          vibeImageUrls.includes(imgUrl)
        );
      });

      if (matchingVibe) {
        setSelectedVibe(matchingVibe);
        // Find the index of the matching vibe to show it in carousel
        const vibeIndex = vibes.findIndex(
          (vibe) => vibe.id === matchingVibe.id
        );
        if (vibeIndex !== -1) {
          setCurrentVibeIndex(vibeIndex);
        }
      }
    }
  }, [preSelectedImages, vibes]);

  const handleVibeSelect = (vibe: PredefinedVibe) => {
    setSelectedVibe(vibe);
  };

  const handleSaveVibe = () => {
    if (selectedVibe) {
      const selectedVibeImages = selectedVibe.images.map((img) => img.url);
      onVibeSelect(selectedVibeImages);
    }
  };

  const nextVibe = () => {
    setCurrentVibeIndex((prev) => (prev + 1) % vibes.length);
  };

  const prevVibe = () => {
    setCurrentVibeIndex((prev) => (prev - 1 + vibes.length) % vibes.length);
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (files && onImageUpload) {
      onImageUpload(files);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files && onImageUpload) {
      onImageUpload(files);
    }
  };

  const currentVibe = vibes[currentVibeIndex];

  return (
    <div className="w-full max-w-6xl mx-auto p-4 flex flex-col">
      {/* Header - Compact */}
      <div className="text-center mb-3">
        <h1 className="text-xl font-bold text-gray-800 mb-1">
          Congratulations on your wedding!
        </h1>
        <p className="text-base text-gray-600">Tell us, what's your vibe?</p>
      </div>

      {/* Vibe Carousel Section - Compact */}
      <div className="mb-4">
        <div className="relative">
          {/* Navigation Arrows */}
          <button
            onClick={prevVibe}
            className="absolute left-2 top-1/2 transform -translate-y-1/2 z-10 bg-white hover:bg-gray-50 p-2 rounded-full shadow-lg border border-gray-200"
          >
            <svg
              className="w-5 h-5 text-gray-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
          </button>

          <button
            onClick={nextVibe}
            className="absolute right-2 top-1/2 transform -translate-y-1/2 z-10 bg-white hover:bg-gray-50 p-2 rounded-full shadow-lg border border-gray-200"
          >
            <svg
              className="w-5 h-5 text-gray-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 5l7 7-7 7"
              />
            </svg>
          </button>

          {/* Vibe Cards Container */}
          <div className="flex justify-center items-center">
            <div className="flex space-x-4 max-w-4xl overflow-hidden">
              {/* Show 3 vibes at a time */}
              {vibes.length > 0 ? (
                [
                  currentVibeIndex,
                  (currentVibeIndex + 1) % vibes.length,
                  (currentVibeIndex + 2) % vibes.length,
                ].map((index) => {
                  const vibe = vibes[index];
                  if (!vibe) return null; // Safety check
                  const isSelected = selectedVibe?.id === vibe.id;

                  return (
                    <div
                      key={vibe.id}
                      className={`flex-shrink-0 w-64 bg-white rounded-lg shadow-lg overflow-hidden border-2 transition-all cursor-pointer ${
                        isSelected ? "border-blue-500" : "border-gray-200"
                      }`}
                      onClick={() => handleVibeSelect(vibe)}
                    >
                      {/* Vibe Images Grid */}
                      <div className="grid grid-cols-2 gap-1 p-3">
                        {(vibe.images || [])
                          .slice(0, 4)
                          .map((image, imgIndex) => (
                            <div
                              key={imgIndex}
                              className="aspect-square overflow-hidden rounded"
                            >
                              <img
                                src={image.url}
                                alt={image.alt_text}
                                className="w-full h-full object-cover"
                              />
                            </div>
                          ))}
                      </div>

                      {/* Vibe Name */}
                      <div className="p-3 text-center">
                        <h3 className="text-base font-semibold text-gray-800">
                          {vibe.name}
                        </h3>
                      </div>
                    </div>
                  );
                })
              ) : (
                <div className="text-center text-gray-500 py-8">
                  Loading vibes...
                </div>
              )}
            </div>
          </div>

          {/* Carousel Indicators */}
          <div className="flex justify-center mt-3 space-x-2">
            {vibes.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentVibeIndex(index)}
                className={`w-2 h-2 rounded-full transition-colors ${
                  index === currentVibeIndex ? "bg-purple-600" : "bg-gray-300"
                }`}
              />
            ))}
          </div>
        </div>
      </div>

      {/* Image Upload Section - Compact */}
      <div className="mb-3">
        <h2 className="text-base font-semibold text-gray-800 mb-1 text-center">
          Have a vibe in mind?
        </h2>
        <p className="text-xs text-gray-600 mb-2 text-center">
          Upload them below, we will analyse and suggest your perfect vibe
        </p>

        {/* Upload Area */}
        <div
          className={`max-w-lg mx-auto border-2 border-dashed rounded-lg p-3 text-center transition-colors ${
            isDragging
              ? "border-purple-500 bg-purple-50"
              : "border-gray-300 hover:border-purple-400"
          }`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <div className="space-y-2">
            <svg
              className="mx-auto h-8 w-8 text-gray-400"
              stroke="currentColor"
              fill="none"
              viewBox="0 0 48 48"
            >
              <path
                d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                strokeWidth={2}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <div>
              <p className="text-sm font-medium text-gray-700">Upload images</p>
              <p className="text-xs text-gray-500 mt-1">
                Drag and drop images here, or click to select files
              </p>
            </div>
            <input
              type="file"
              multiple
              accept="image/*"
              onChange={handleFileUpload}
              className="hidden"
              id="image-upload"
            />
            <label
              htmlFor="image-upload"
              className="inline-flex items-center px-3 py-1.5 border border-transparent text-xs font-medium rounded-md text-white bg-purple-600 hover:bg-purple-700 cursor-pointer"
            >
              Choose files
            </label>
          </div>
        </div>

        {/* Next Button - Inside Upload Section */}
        {selectedVibe && (
          <div className="text-center mt-3">
            <button
              onClick={handleSaveVibe}
              disabled={loading}
              className={`px-6 py-2 rounded-lg font-medium transition-colors text-sm ${
                loading
                  ? "bg-gray-400 cursor-not-allowed text-white"
                  : "bg-gradient-to-r from-purple-600 to-purple-700 hover:from-purple-700 hover:to-purple-800 text-white"
              }`}
            >
              {loading ? "Processing..." : "Next"}
            </button>
          </div>
        )}

        {/* Uploaded Images Preview - Compact */}
        {uploadedImages.length > 0 && (
          <div className="max-w-xl mx-auto mt-3 space-y-2">
            <h3 className="font-medium text-gray-800 text-center text-sm">
              Your uploaded images:
            </h3>
            <div className="grid grid-cols-4 gap-1">
              {uploadedImages.map((image, index) => (
                <div
                  key={index}
                  className="aspect-square overflow-hidden rounded"
                >
                  <img
                    src={image}
                    alt={`Uploaded ${index + 1}`}
                    className="w-full h-full object-cover"
                  />
                </div>
              ))}
            </div>
            {/* Pending Upload Indicator */}
            {pendingImagesCount > 0 && (
              <div className="text-center mt-2">
                <p className="text-xs text-amber-600 bg-amber-50 px-2 py-1 rounded">
                  ⏳ {pendingImagesCount} image
                  {pendingImagesCount > 1 ? "s" : ""} will be uploaded when you
                  sign out
                </p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Bottom Navigation - Compact */}
      {onBack && (
        <div className="flex justify-start items-center pt-3 border-t border-gray-200">
          <button
            onClick={onBack}
            className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors text-sm"
          >
            Back
          </button>
        </div>
      )}
    </div>
  );
};
