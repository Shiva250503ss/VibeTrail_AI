import { ContributeVibeRequest, CommunityVibeContribution, PredefinedVibe } from "@/types/Vibe";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function contributeVibeToCommunity(contribution: ContributeVibeRequest): Promise<CommunityVibeContribution> {
  const response = await fetch(`${API_BASE_URL}/v1/community-vibes`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(contribution),
  });

  if (!response.ok) {
    throw new Error(`Failed to contribute vibe: ${response.statusText}`);
  }

  return response.json();
}

export async function getCommunityVibes(): Promise<PredefinedVibe[]> {
  try {
  const response = await fetch(`${API_BASE_URL}/v1/community-vibes`, {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`Failed to fetch community vibes: ${response.statusText}`);
  }

  const data = await response.json();
  return data.vibes || [];
  } catch (error) {
    // Handle network errors gracefully (e.g., when backend is not running)
    console.log("Community vibes service unavailable, returning empty array");
    return [];
  }
}

export async function getCommunityVibeById(vibeId: string): Promise<PredefinedVibe> {
  const response = await fetch(`${API_BASE_URL}/v1/community-vibes/${vibeId}`, {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`Failed to fetch community vibe: ${response.statusText}`);
  }

  return response.json();
}

export async function incrementVibeUsage(vibeId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/v1/community-vibes/${vibeId}/usage`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`Failed to increment vibe usage: ${response.statusText}`);
  }
}

export async function searchCommunityVibes(query: string): Promise<PredefinedVibe[]> {
  const response = await fetch(`${API_BASE_URL}/v1/community-vibes/search?q=${encodeURIComponent(query)}`, {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`Failed to search community vibes: ${response.statusText}`);
  }

  const data = await response.json();
  return data.vibes || [];
} 