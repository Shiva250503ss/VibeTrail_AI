import React, { useState, useRef } from "react";
import { uploadMultipleImages } from "@/services/imageUpload";
import { autoSaveVibeToCommunity } from "@/services/autoVibeProcessor";

interface VibeImageUploadProps {
  onUploadComplete: (images: string[]) => void;
  onBack: () => void;
  uploadedImages: string[];
  eventId?: string;
}

export const VibeImageUpload: React.FC<VibeImageUploadProps> = ({
  onUploadComplete,
  onBack,
  uploadedImages,
  eventId,
}) => {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [images, setImages] = useState<string[]>(uploadedImages);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files);
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleFiles(e.target.files);
    }
  };

  const handleFiles = async (files: FileList) => {
    if (!eventId) {
      alert("No event ID available. Please save your event first.");
      return;
    }

    setUploading(true);

    try {
      // Convert FileList to Array
      const fileArray = Array.from(files);

      // Upload to Firebase
      const uploadedUrls = await uploadMultipleImages(fileArray, eventId);

      // Add to local state
      setImages((prev) => [...prev, ...uploadedUrls]);
    } catch (error) {
      console.error("Error uploading images:", error);
      alert("Failed to upload images. Please try again.");
    } finally {
      setUploading(false);
    }
  };

  const removeImage = (index: number) => {
    setImages((prev) => prev.filter((_, i) => i !== index));
  };

  const handleContinue = () => {
    onUploadComplete(images);
  };

  const handleUseVibe = async () => {
    if (!eventId) {
      alert("No event ID available. Please save your event first.");
      return;
    }

    try {
      // Auto-save to community vibes with AI-generated metadata
      const vibeId = await autoSaveVibeToCommunity(eventId, images);
      console.log("Vibe auto-saved to community with ID:", vibeId);
      console.log("Vibe selection complete with uploaded images!");

      // Call the parent callback to continue the flow
      onUploadComplete(images);
    } catch (error) {
      console.error("Error auto-saving vibe:", error);
      // Still continue the flow even if auto-save fails
      onUploadComplete(images);
    }
  };

  const openFileDialog = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-8">
        <button
          onClick={onBack}
          className="flex items-center text-gray-600 hover:text-gray-800 transition-colors"
        >
          <svg
            className="w-5 h-5 mr-2"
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
          Back
        </button>
        <h2 className="text-2xl font-bold text-gray-800">
          Upload your inspiration images
        </h2>
        <div className="w-20"></div> {/* Spacer for centering */}
      </div>

      {/* Upload Area */}
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          dragActive
            ? "border-purple-500 bg-purple-50"
            : "border-gray-300 bg-gray-50 hover:border-gray-400"
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg
            className="w-8 h-8 text-purple-600"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
        </div>

        <h3 className="text-lg font-semibold text-gray-800 mb-2">
          {dragActive ? "Drop your images here" : "Drag & drop images here"}
        </h3>

        <p className="text-gray-600 mb-4">
          Upload up to 12 inspiration images from Pinterest, Instagram, or your
          camera roll
        </p>

        <button
          onClick={openFileDialog}
          disabled={uploading}
          className={`bg-purple-600 text-white px-6 py-3 rounded-lg hover:bg-purple-700 transition-colors ${
            uploading ? "opacity-50 cursor-not-allowed" : ""
          }`}
        >
          {uploading ? "Uploading..." : "Choose Files"}
        </button>

        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept="image/*"
          onChange={handleFileInput}
          className="hidden"
        />

        <p className="text-sm text-gray-500 mt-2">
          We'll analyze your images and suggest the perfect vibe
        </p>
      </div>

      {/* Uploaded Images Grid */}
      {images.length > 0 && (
        <div className="mt-8">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">
            Uploaded Images ({images.length}/12)
          </h3>

          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {images.map((image, index) => (
              <div key={index} className="relative group">
                <img
                  src={image}
                  alt={`Inspiration ${index + 1}`}
                  className="w-full h-32 object-cover rounded-lg"
                />
                <button
                  onClick={() => removeImage(index)}
                  className="absolute top-2 right-2 w-6 h-6 bg-red-500 text-white rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <svg
                    className="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M6 18L18 6M6 6l12 12"
                    />
                  </svg>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Use Vibe Button */}
      {images.length > 0 && (
        <div className="mt-8 text-center">
          <button
            onClick={handleUseVibe}
            disabled={uploading}
            className={`bg-purple-600 text-white px-8 py-3 rounded-lg hover:bg-purple-700 transition-colors font-medium ${
              uploading ? "opacity-50 cursor-not-allowed" : ""
            }`}
          >
            Use this vibe ({images.length} image{images.length !== 1 ? "s" : ""}
            )
          </button>
        </div>
      )}
    </div>
  );
};
