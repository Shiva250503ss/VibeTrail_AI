import { ref, uploadBytes, getDownloadURL } from "firebase/storage";
import { storage } from "@/lib/firebase";

export async function uploadImage(file: File, userId: string, type: 'venue' | 'vibe', imageName: string) {
  const storageRef = ref(storage, `users/${userId}/${type}/${imageName}`);
  await uploadBytes(storageRef, file);
  const url = await getDownloadURL(storageRef);
  return url;
}

export async function uploadMultipleImages(files: File[], userId: string, type: 'venue' | 'vibe') {
  const uploadPromises = files.map((file, index) => {
    const imageName = `${type}_image_${Date.now()}_${index}.${file.name.split('.').pop()}`;
    return uploadImage(file, userId, type, imageName);
  });
  
  return Promise.all(uploadPromises);
}

export async function deleteImage(imageUrl: string) {
  // Implementation for deleting images if needed
  // You'll need to extract the path from the URL and use deleteObject
  console.log('Delete image:', imageUrl);
} 