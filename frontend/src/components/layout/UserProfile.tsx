"use client";

import { useEffect, useState } from "react";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { LoginModal } from "@/components/auth/LoginModal";
import { SignupModal } from "@/components/auth/SignupModal";
import { ForgotPasswordModal } from "@/components/auth/ForgotPasswordModal";
import { auth } from "@/lib/firebase";
import { onAuthStateChanged, User, signOut } from "firebase/auth";
import { useModalStore } from "@/store/modalStore";
import { useRouter } from "next/navigation";
import { uploadPendingImages } from "@/services/lazyUploadService";

export default function UserProfile() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoggingOut, setIsLoggingOut] = useState(false);
  const { setModal } = useModalStore();
  const router = useRouter();

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, (currentUser) => {
      setUser(currentUser);

      // If user is not authenticated and we're not on the front page, redirect
      if (!currentUser && window.location.pathname !== "/") {
        router.push("/");
      }
    });
    return () => unsubscribe();
  }, [router]);

      const handleLogout = async () => {
    try {
      setIsLoggingOut(true);

      // Upload any pending vibe images before signing out
      if (user?.uid) {
        try {
          await uploadPendingImages(user.uid);
          console.log("Pending images uploaded successfully before logout");
        } catch (uploadError) {
          console.error("Error uploading pending images:", uploadError);
          // Continue with logout even if upload fails
        }
      }

      // Clear localStorage to remove any cached data
      localStorage.removeItem("selectedVibeImages");
      localStorage.removeItem("vibeName");

        await signOut(auth);
      // Redirect to front page after successful logout
      router.push("/");
    } catch (error) {
      console.error("Error signing out:", error);
      setIsLoggingOut(false);
    }
    };

  const getInitials = (name: string | null | undefined) => {
    if (!name) return "G";
    const names = name.split(" ");
    if (names.length > 1) {
      return names[0][0] + names[names.length - 1][0];
    }
    return name[0];
  };

  return (
    <div className="p-4">
      <div className="flex items-center gap-4 mb-4">
        <Avatar>
          {user?.photoURL && (
            <AvatarImage src={user.photoURL} alt={user.displayName || "User"} />
          )}
          <AvatarFallback>{getInitials(user?.displayName)}</AvatarFallback>
        </Avatar>
        <div>
          <p className="font-semibold">{user ? user.displayName : "Guest"}</p>
          <p className="text-sm text-primary">Title</p>
        </div>
      </div>
      {user ? (
        <Button
          variant="outline"
          className="w-full"
          onClick={handleLogout}
          disabled={isLoggingOut}
        >
          {isLoggingOut ? "Signing out..." : "Logout"}
        </Button>
      ) : (
        <div className="flex gap-2">
          <Button
            onClick={() => setModal("login")}
            className="w-full bg-gray-800 text-white hover:bg-gray-700"
          >
            Login
          </Button>
          <Button
            onClick={() => setModal("signup")}
            variant="outline"
            className="w-full"
          >
            Signup
          </Button>
        </div>
      )}
      <LoginModal />
      <SignupModal />
      <ForgotPasswordModal />
    </div>
  );
}
