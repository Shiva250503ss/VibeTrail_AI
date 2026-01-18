"use client";

import { Sidebar } from "@/components/layout/sidebar";
import { Button } from "@/components/ui/button";
import { useRouter, useSearchParams } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { useState, useEffect } from "react";
import { useCurrentUser } from "@/hooks/useCurrentUser";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { getUserEventState } from "@/services/userEventService";

const rusticImages = [
  {
    src: "https://placehold.co/400x500.png",
    alt: "Rustic wedding couple",
    aiHint: "rustic wedding couple",
    className: "col-span-2 row-span-2",
  },
  {
    src: "https://placehold.co/300x250.png",
    alt: "Rustic barn venue",
    aiHint: "rustic barn",
  },
  {
    src: "https://placehold.co/300x250.png",
    alt: "Couple under string lights",
    aiHint: "wedding string lights",
  },
  {
    src: "https://placehold.co/300x250.png",
    alt: "Rustic wedding reception table",
    aiHint: "wedding reception",
  },
  {
    src: "https://placehold.co/300x250.png",
    alt: "Bridesmaids in rustic setting",
    aiHint: "rustic bridesmaids",
  },
  {
    src: "https://placehold.co/300x250.png",
    alt: "Wedding table setting",
    aiHint: "wedding table",
  },
  {
    src: "https://placehold.co/300x250.png",
    alt: "Rustic wedding welcome sign",
    aiHint: "wedding sign",
  },
];

export default function RecommendationsClient() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { user } = useCurrentUser();
  const [selectedVibeImages, setSelectedVibeImages] = useState<string[]>([]);
  const [vibeName, setVibeName] = useState("Your Selected Vibe");
  const [hasStoredVibe, setHasStoredVibe] = useState(false);

  useEffect(() => {
    const vibeParam = searchParams.get("vibe");
    console.log("Vibe param:", vibeParam);

    if (vibeParam) {
      try {
        const vibeData = JSON.parse(decodeURIComponent(vibeParam));
        console.log("Parsed vibe data:", vibeData);
        console.log("Number of images:", vibeData.length);
        setSelectedVibeImages(vibeData);
        setHasStoredVibe(true);

        // Store the vibe data in localStorage for persistence
        localStorage.setItem("selectedVibeImages", JSON.stringify(vibeData));
        localStorage.setItem("vibeName", "Your Selected Vibe");

        // Extract vibe name from the first image URL or use a default
        if (vibeData.length > 0) {
          setVibeName("Your Selected Vibe");
        }
      } catch (error) {
        console.error("Error parsing vibe data:", error);
      }
    } else {
      // Try to load from Firestore first (if authenticated), then localStorage
      const loadVibeData = async () => {
        if (user?.uid) {
          try {
            const userState = await getUserEventState(user.uid);
            if (userState?.vibeImages && userState.vibeImages.length > 0) {
              console.log(
                "Loaded vibe data from Firestore:",
                userState.vibeImages
              );
              setSelectedVibeImages(userState.vibeImages);
              setHasStoredVibe(true);
              setVibeName("Your Selected Vibe");
              return;
            }
          } catch (error) {
            console.error("Error loading from Firestore:", error);
          }
        }

        // Fallback to localStorage
        const storedVibeImages = localStorage.getItem("selectedVibeImages");
        const storedVibeName = localStorage.getItem("vibeName");

        if (storedVibeImages) {
          try {
            const vibeData = JSON.parse(storedVibeImages);
            console.log("Loaded vibe data from localStorage:", vibeData);
            setSelectedVibeImages(vibeData);
            setHasStoredVibe(true);
            if (storedVibeName) {
              setVibeName(storedVibeName);
            }
          } catch (error) {
            console.error("Error parsing stored vibe data:", error);
          }
        } else {
          console.log("No stored vibe data found, using fallback");
          setHasStoredVibe(false);
        }
      };

      loadVibeData();
    }
  }, [searchParams, user]);

  // Create image objects from the selected vibe images (show only 8)
  console.log("Selected vibe images length:", selectedVibeImages.length);
  console.log("Selected vibe images:", selectedVibeImages);
  console.log("Has stored vibe:", hasStoredVibe);

  const displayImages =
    selectedVibeImages.length > 0 && hasStoredVibe
      ? selectedVibeImages.slice(0, 8).map((imageUrl, index) => ({
          src: imageUrl,
          alt: `Selected vibe image ${index + 1}`,
          aiHint: "selected vibe",
          className: index === 0 ? "col-span-2 row-span-2" : "",
        }))
      : rusticImages; // Fallback to placeholder images

  console.log("Display images:", displayImages);

  return (
    <AuthGuard>
      <div className="flex h-screen bg-background">
        <Sidebar />
        <main className="flex-1 flex flex-col p-8 overflow-y-auto">
          {/* Header */}
          <div className="relative mb-4 mt-[2rem]">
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
            <div className="w-full max-w-4xl text-center">
              <div className="flex justify-center mb-4">
                <div className="bg-primary/10 text-primary p-3 rounded-xl">
                  <svg
                    width="32"
                    height="32"
                    viewBox="0 0 24 24"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M12 2L12 2C14.2091 2 16 3.79086 16 6V8C16 10.2091 14.2091 12 12 12V12C9.79086 12 8 10.2091 8 8V6C8 3.79086 9.79086 2 12 2V2Z"
                      stroke="hsl(var(--primary))"
                      strokeWidth="1.5"
                    />
                    <path
                      d="M12 12L12 22"
                      stroke="hsl(var(--primary))"
                      strokeWidth="1.5"
                      strokeLinecap="round"
                    />
                    <path
                      d="M8 22H16"
                      stroke="hsl(var(--primary))"
                      strokeWidth="1.5"
                      strokeLinecap="round"
                    />
                    <path
                      d="M5 16H19"
                      stroke="hsl(var(--primary))"
                      strokeWidth="1.5"
                      strokeLinecap="round"
                    />
                  </svg>
                </div>
              </div>
              <h1 className="text-3xl font-bold text-foreground mb-2">
                Here is Your Vibe!
              </h1>
              <p className="text-muted-foreground mb-8">
                Based on the deep florals and color palette in your images, we
                think
                <br /> your vibe is
              </p>
              <div className="relative">
                <div className="grid grid-cols-4 gap-4 auto-rows-fr">
                  {displayImages.map((image, index) => (
                    <div
                      key={index}
                      className={`relative rounded-lg overflow-hidden ${
                        image.className || ""
                      }`}
                    >
                      <img
                        src={image.src}
                        alt={image.alt}
                        className="w-full h-full object-cover"
                        data-ai-hint={image.aiHint}
                      />
                    </div>
                  ))}
                </div>
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="bg-white/80 backdrop-blur-sm p-4 rounded-lg">
                    <span className="text-2xl font-semibold text-foreground">
                      {vibeName}
                    </span>
                  </div>
                </div>
              </div>
              <div className="flex justify-center gap-4 mt-8">
                <Button
                  variant="outline"
                  size="lg"
                  className="px-12 py-6 text-lg border-gray-300 text-gray-700 hover:bg-gray-50"
                  onClick={() => router.push("/vibe")}
                >
                  <ArrowLeft className="h-5 w-5 mr-2" />
                  Back
                </Button>
                <Button
                  size="lg"
                  className="px-12 py-6 text-lg bg-gradient-to-r from-[#6A5ACD] to-[#BDB2FF] text-white"
                  onClick={() => router.push("/scene-selection")}
                >
                  Next
                </Button>
              </div>
            </div>
          </div>
        </main>
      </div>
    </AuthGuard>
  );
}
