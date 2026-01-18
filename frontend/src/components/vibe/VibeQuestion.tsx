import React from "react";

interface VibeQuestionProps {
  onAnswer: (hasVibeInMind: boolean) => void;
}

export const VibeQuestion: React.FC<VibeQuestionProps> = ({ onAnswer }) => {
  return (
    <div className="text-center">
      <h2 className="text-3xl font-bold text-gray-800 mb-8">
        Do you have a vibe in mind?
      </h2>

      <p className="text-lg text-gray-600 mb-12 max-w-2xl mx-auto">
        Help us understand your vision by either uploading inspiration images or
        browsing our curated vibe suggestions.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-4xl mx-auto">
        <button
          onClick={() => onAnswer(true)}
          className="p-8 border-2 border-gray-300 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition-all duration-200 group"
        >
          <div className="text-center">
            <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-purple-200 transition-colors">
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
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                />
              </svg>
            </div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">
              Yes, I have inspiration images
            </h3>
            <p className="text-gray-600 mb-4">
              Upload photos from Pinterest, Instagram, or your camera roll.
              We'll analyze them and suggest the perfect vibe for your event.
            </p>
            <div className="text-sm text-purple-600 font-medium">
              Upload up to 12 images →
            </div>
          </div>
        </button>

        <button
          onClick={() => onAnswer(false)}
          className="p-8 border-2 border-gray-300 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition-all duration-200 group"
        >
          <div className="text-center">
            <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-purple-200 transition-colors">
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
                  d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"
                />
              </svg>
            </div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">
              No, show me options
            </h3>
            <p className="text-gray-600 mb-4">
              Browse our curated collection of vibe styles with beautiful
              examples. Find the perfect aesthetic for your special day.
            </p>
            <div className="text-sm text-purple-600 font-medium">
              Browse 5 curated vibes →
            </div>
          </div>
        </button>
      </div>

      <div className="mt-8 text-sm text-gray-500">
        Don't worry - you can always change your mind later!
      </div>
    </div>
  );
};
