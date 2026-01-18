"use client";

import { useState, useEffect } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { VibeFlow } from "@/components/vibe/VibeFlow";
import { useVibeSelection } from "@/hooks/useVibeSelection";
import { useRouter } from "next/navigation";
import { useCurrentUser } from "@/hooks/useCurrentUser";
import { AuthGuard } from "@/components/auth/AuthGuard";
import {
  getUserEventState,
  updateVibeImages,
  updateLastStep,
} from "@/services/userEventService";

export default function VibeClient() {
  const router = useRouter();
  const { user } = useCurrentUser();
  const [selectedVibes, setSelectedVibes] = useState<string[]>([]);
  const { vibes, loading, loadVibes } = useVibeSelection("sample-event-id");

  useEffect(() => {
    loadVibes();
  }, [loadVibes]);

  // Load user's saved vibe state on mount
  useEffect(() => {
    const loadUserState = async () => {
      if (user?.uid) {
        const userState = await getUserEventState(user.uid);
        if (userState?.vibeImages && userState.vibeImages.length > 0) {
          setSelectedVibes(userState.vibeImages);
          console.log("Loaded previous vibe selection:", userState.vibeImages);
        }
      }
    };

    loadUserState();
  }, [user]);

  const handleVibeSelect = async (selectedImages: string[]) => {
    setSelectedVibes(selectedImages);
    console.log("Selected vibes:", selectedImages);

    // Save to Firestore if user is authenticated
    if (user?.uid) {
      try {
        await updateVibeImages(user.uid, selectedImages);
        await updateLastStep(user.uid, "recommendations");
        console.log("Vibe selection saved to Firestore");
      } catch (error) {
        console.error("Error saving vibe selection:", error);
      }
    }

    // Navigate to the next step (recommendations page) with vibe data
    router.push(
      `/recommendations?vibe=${encodeURIComponent(
        JSON.stringify(selectedImages)
      )}`
    );
  };

  const handleBack = () => {
    router.push("/venues");
  };

  return (
    <AuthGuard>
      <div className="flex h-screen bg-background">
        <Sidebar />
        <main className="flex-1 flex flex-col p-8 overflow-y-auto">
          <div className="relative mb-4 mt-2">
            <div
              className="absolute inset-0 flex items-center"
              aria-hidden="true"
            >
              <div className="w-full border-t border-gray-300" />
            </div>
            <div className="relative flex justify-center">
              <span
                className="bg-background px-4 text-primary"
                style={{
                  fontFamily: "'Pacifico', cursive",
                  fontSize: "2.5rem",
                }}
              >
                V
              </span>
            </div>
          </div>

          <div className="flex-1 flex flex-col items-center justify-center">
            <div className="w-full max-w-6xl">
              <div className="text-center mb-8">
                <h1 className="text-3xl font-bold text-foreground mb-2">
                  What's your vibe?
                </h1>
                <p className="text-muted-foreground">
                  Select from our curated vibes or upload your own images
                </p>
              </div>

              <VibeFlow
                vibes={vibes}
                onVibeSelect={handleVibeSelect}
                loading={loading}
                eventId="sample-event-id"
                preSelectedImages={selectedVibes}
                onBack={handleBack}
              />
            </div>
          </div>
        </main>
      </div>
    </AuthGuard>
  );
}
