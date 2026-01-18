import { uploadMultipleImages } from './imageUpload';
import { updateVibeImages } from './userEventService';

export interface PendingImage {
  file: File;
  id: string;
  url: string;
}

export const uploadPendingImages = async (userId: string): Promise<string[]> => {
  try {
    // Get pending images from localStorage
    const pendingImagesJson = localStorage.getItem('pendingVibeImages');
    if (!pendingImagesJson) {
      console.log('No pending images to upload');
      return [];
    }

    const pendingImages: PendingImage[] = JSON.parse(pendingImagesJson);
    
    if (pendingImages.length === 0) {
      console.log('No pending images to upload');
      return [];
    }

    // Extract files from pending images
    const files = pendingImages.map(img => img.file);

    // Upload to Firebase Storage
    console.log(`Uploading ${files.length} pending images...`);
    const uploadedUrls = await uploadMultipleImages(files, userId, 'vibe');

    // Update Firestore with uploaded URLs
    await updateVibeImages(userId, uploadedUrls);

    // Clear pending images from localStorage
    localStorage.removeItem('pendingVibeImages');

    console.log('Pending images uploaded successfully:', uploadedUrls);
    return uploadedUrls;

  } catch (error) {
    console.error('Error uploading pending images:', error);
    throw error;
  }
};

export const getPendingImagesCount = (): number => {
  try {
    const pendingImagesJson = localStorage.getItem('pendingVibeImages');
    if (!pendingImagesJson) return 0;
    
    const pendingImages: PendingImage[] = JSON.parse(pendingImagesJson);
    return pendingImages.length;
  } catch (error) {
    console.error('Error getting pending images count:', error);
    return 0;
  }
};

export const clearPendingImages = (): void => {
  localStorage.removeItem('pendingVibeImages');
  console.log('Pending images cleared');
}; 