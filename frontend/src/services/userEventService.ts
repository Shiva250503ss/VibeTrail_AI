import { doc, getDoc, setDoc, updateDoc, Timestamp } from 'firebase/firestore';
import { db } from '@/lib/firebase';

export interface UserEventState {
  venueImages: string[];
  vibeImages: string[];
  selectedVibeId: string | null;
  lastStep: 'venue' | 'vibe' | 'recommendations' | 'storyboard';
  updatedAt: Timestamp;
  eventType: string | null;
  guestCount: number | null;
}

export async function getUserEventState(uid: string): Promise<UserEventState | null> {
  try {
    const docRef = doc(db, 'users', uid, 'eventState', 'current');
    const docSnap = await getDoc(docRef);
    
    if (docSnap.exists()) {
      return docSnap.data() as UserEventState;
    }
    return null;
  } catch (error) {
    console.error('Error fetching user event state:', error);
    return null;
  }
}

export async function saveUserEventState(uid: string, state: Partial<UserEventState>): Promise<void> {
  try {
    const docRef = doc(db, 'users', uid, 'eventState', 'current');
    const updateData = {
      ...state,
      updatedAt: Timestamp.now()
    };
    
    await setDoc(docRef, updateData, { merge: true });
  } catch (error) {
    console.error('Error saving user event state:', error);
    throw error;
  }
}

export async function updateVenueImages(uid: string, venueImages: string[]): Promise<void> {
  await saveUserEventState(uid, { venueImages });
}

export async function updateVibeImages(uid: string, vibeImages: string[]): Promise<void> {
  await saveUserEventState(uid, { vibeImages });
}

export async function updateSelectedVibe(uid: string, vibeId: string): Promise<void> {
  await saveUserEventState(uid, { selectedVibeId: vibeId });
}

export async function updateLastStep(uid: string, step: UserEventState['lastStep']): Promise<void> {
  await saveUserEventState(uid, { lastStep: step });
} 