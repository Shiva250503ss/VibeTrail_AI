'use client';

import { useState, useRef, DragEvent, useId } from 'react';
import { Sidebar } from '@/components/layout/sidebar';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ArrowLeft, Upload, X } from 'lucide-react';
import Image from 'next/image';
import Link from 'next/link';
import { Input } from '@/components/ui/input';
import { cn } from '@/lib/utils';
import { useRouter } from 'next/navigation';

interface ImageItem {
  src: string;
  alt: string;
  aiHint: string;
}

interface Scene {
    id: string;
    title: string;
    customTitle: string;
    locationImage: ImageItem | null;
    vibeImages: (ImageItem | null)[];
}

const initialVibeImages: ImageItem[] = Array(10).fill({ src: 'https://placehold.co/150x150.png', alt: 'Vibe image', aiHint: 'wedding vibe' });
const initialVenueImages: ImageItem[] = Array(10).fill({ src: 'https://placehold.co/150x150.png', alt: 'Venue image', aiHint: 'wedding venue' });

const sceneOptions = ['Ceremony', 'Cocktail Hour', 'Reception', 'First Dance', 'First Look', 'Getting Ready', 'Send Off', 'Other'];
const MAX_SCENES = 3;

export default function SceneSelectionClient() {
  const uniqueId = useId();
  const router = useRouter();
  const [scenes, setScenes] = useState<Scene[]>([
    { id: `scene-1-${uniqueId}`, title: 'Ceremony', customTitle: '', locationImage: null, vibeImages: Array(4).fill(null) }
  ]);
  
  const [vibeImages, setVibeImages] = useState<ImageItem[]>(initialVibeImages);
  const [venueImages, setVenueImages] = useState<ImageItem[]>(initialVenueImages);
  
  const [draggingOverLocation, setDraggingOverLocation] = useState<string | null>(null);
  const [draggingOverVibe, setDraggingOverVibe] = useState<{ sceneId: string; index: number } | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragStart = (e: DragEvent<HTMLImageElement>, image: ImageItem) => {
    e.dataTransfer.setData('image/json', JSON.stringify(image));
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>, sceneId: string, dropZone: 'location' | 'vibe', index?: number) => {
    e.preventDefault();
    const imageData = e.dataTransfer.getData('image/json');
    if (imageData) {
      const image = JSON.parse(imageData);
      setScenes(prevScenes => prevScenes.map(scene => {
        if (scene.id === sceneId) {
          if (dropZone === 'location') {
            return { ...scene, locationImage: image };
          } else if (dropZone === 'vibe' && index !== undefined) {
            const newVibeImages = [...scene.vibeImages];
            newVibeImages[index] = image;
            return { ...scene, vibeImages: newVibeImages };
          }
        }
        return scene;
      }));
    }
    setDraggingOverLocation(null);
    setDraggingOverVibe(null);
  };

  const handleDragOver = (e: DragEvent<HTMLDivElement>, sceneId: string, dropZone: 'location' | 'vibe', index?: number) => {
    e.preventDefault();
    if (dropZone === 'location') {
        setDraggingOverLocation(sceneId);
    }
    if(dropZone === 'vibe' && index !== undefined) {
        setDraggingOverVibe({ sceneId, index });
    }
  };

  const handleDragLeave = () => {
    setDraggingOverLocation(null);
    setDraggingOverVibe(null);
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        const newImage: ImageItem = {
          src: reader.result as string,
          alt: file.name,
          aiHint: 'uploaded image'
        };
        setVibeImages(prev => [newImage, ...prev]);
      };
      reader.readAsDataURL(file);
    }
  };

  const removeImage = (sceneId: string, dropZone: 'location' | 'vibe', index?: number) => {
    setScenes(prevScenes => prevScenes.map(scene => {
        if (scene.id === sceneId) {
            if (dropZone === 'location') {
                return { ...scene, locationImage: null };
            } else if (dropZone === 'vibe' && index !== undefined) {
                const newVibeImages = [...scene.vibeImages];
                newVibeImages[index] = null;
                return { ...scene, vibeImages: newVibeImages };
            }
        }
        return scene;
    }));
  }

  const handleSceneTitleChange = (sceneId: string, newTitle: string) => {
    setScenes(prevScenes => prevScenes.map(scene => 
        scene.id === sceneId ? { ...scene, title: newTitle, customTitle: newTitle === 'Other' ? scene.customTitle : '' } : scene
    ));
  };
  
  const handleCustomTitleChange = (sceneId: string, customTitle: string) => {
      setScenes(prevScenes => prevScenes.map(scene => 
          scene.id === sceneId ? { ...scene, customTitle } : scene
      ));
  };

  const addScene = () => {
    if (scenes.length < MAX_SCENES) {
      const nextSceneNumber = scenes.length + 1;
      const defaultTitle = sceneOptions[nextSceneNumber-1] || 'Other';
      setScenes(prev => [
        ...prev, 
        { id: `scene-${nextSceneNumber}-${uniqueId}`, title: defaultTitle, customTitle: '', locationImage: null, vibeImages: Array(4).fill(null) }
      ]);
    }
  };

  return (
    <div className="flex h-screen bg-background text-foreground">
      <Sidebar />
      <main className="flex-1 flex flex-col p-6 overflow-y-auto">
        <header className="flex items-center gap-4 mb-6">
          <Link href="/storyboard">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <h1 className="text-2xl font-semibold">Creating Your Storyboard</h1>
        </header>

        <div className="flex-1 space-y-12">
            {scenes.map((scene, sceneIndex) => (
              <div key={scene.id}>
                <h2 className="text-4xl font-bold mb-4">Scene {sceneIndex + 1}</h2>
                
                <div className="mb-8">
                    <h3 className="text-lg font-semibold mb-2">Scene Title</h3>
                    <p className="text-muted-foreground mb-4">Select a scene option below or type your own title</p>
                    <div className="flex flex-wrap gap-2 items-center">
                    {sceneOptions.map(option => (
                        <Button 
                            key={option} 
                            variant={scene.title === option ? 'default' : 'outline'}
                            onClick={() => handleSceneTitleChange(scene.id, option)}
                            className="rounded-full"
                        >
                        {option}
                        </Button>
                    ))}
                    {scene.title === 'Other' && (
                        <Input
                            type="text"
                            placeholder="Enter custom scene title"
                            className="max-w-xs"
                            value={scene.customTitle}
                            onChange={(e) => handleCustomTitleChange(scene.id, e.target.value)}
                        />
                    )}
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-8">
                    <div>
                    <h3 className="text-lg font-semibold mb-2">Scene Location</h3>
                    <p className="text-muted-foreground mb-4">Drag and Drop from the venue images</p>
                    <div 
                        onDrop={(e) => handleDrop(e, scene.id, 'location')}
                        onDragOver={(e) => handleDragOver(e, scene.id, 'location')}
                        onDragLeave={handleDragLeave}
                        className={cn("h-64 bg-muted/50 rounded-lg border border-dashed flex items-center justify-center relative overflow-hidden", { 'border-primary bg-primary/10': draggingOverLocation === scene.id })}
                        >
                        {scene.locationImage ? (
                            <>
                                <Image src={scene.locationImage.src} alt={scene.locationImage.alt} layout="fill" className="object-cover" />
                                <Button variant="destructive" size="icon" className="absolute top-2 right-2 h-6 w-6 z-10" onClick={() => removeImage(scene.id, 'location')}>
                                    <X className="h-4 w-4"/>
                                </Button>
                            </>
                        ) : (
                            <p className="text-muted-foreground">Drop here</p>
                        )}
                    </div>
                    </div>
                    <div>
                    <h3 className="text-lg font-semibold mb-2">Scene Vibe</h3>
                    <p className="text-muted-foreground mb-4">Drag and Drop from VibeBoard</p>
                    <div className="grid grid-cols-2 gap-4">
                        {scene.vibeImages.map((image, index) => (
                            <div 
                                key={index}
                                onDrop={(e) => handleDrop(e, scene.id, 'vibe', index)}
                                onDragOver={(e) => handleDragOver(e, scene.id, 'vibe', index)}
                                onDragLeave={handleDragLeave}
                                className={cn("h-32 bg-muted/50 rounded-lg border border-dashed flex items-center justify-center relative overflow-hidden", { 'border-primary bg-primary/10': draggingOverVibe?.sceneId === scene.id && draggingOverVibe?.index === index})}
                                >
                                {image ? (
                                    <>
                                        <Image src={image.src} alt={image.alt} layout="fill" className="object-cover" />
                                        <Button variant="destructive" size="icon" className="absolute top-2 right-2 h-6 w-6 z-10" onClick={() => removeImage(scene.id, 'vibe', index)}>
                                            <X className="h-4 w-4"/>
                                        </Button>
                                    </>
                                ) : (
                                    <p className="text-muted-foreground text-sm">Drop here</p>
                                )}
                            </div>
                        ))}
                    </div>
                    </div>
                </div>
              </div>  
            ))}
        </div>

        <footer className="flex justify-end items-center gap-4 mt-8">
            <Button 
              variant="outline" 
              size="lg"
              onClick={addScene}
              disabled={scenes.length >= MAX_SCENES}
            >
              Add scene {scenes.length + 1}/{MAX_SCENES}
            </Button>
            <Button size="lg" className="bg-gradient-to-r from-[#6A5ACD] to-[#BDB2FF] text-white" onClick={() => router.push('/storyboard-generator')}>Next</Button>
        </footer>
      </main>

      <aside className="w-80 flex-shrink-0 bg-white border-l p-4">
        <Tabs defaultValue="vibeBoard" className="w-full">
            <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="vibeBoard">VibeBoard</TabsTrigger>
                <TabsTrigger value="venueImages">Venue Images</TabsTrigger>
            </TabsList>
            <TabsContent value="vibeBoard" className="mt-4 h-[calc(100vh-8rem)] overflow-y-auto">
                <div className="grid grid-cols-2 gap-4">
                    <Card 
                        className="flex flex-col items-center justify-center p-4 border-dashed h-[150px] cursor-pointer hover:border-primary hover:bg-primary/10"
                        onClick={handleUploadClick}
                    >
                        <Upload className="h-8 w-8 text-muted-foreground mb-2" />
                        <p className="text-sm text-muted-foreground">Upload</p>
                        <input type="file" ref={fileInputRef} onChange={handleFileChange} className="hidden" accept="image/*" />
                    </Card>
                    {vibeImages.map((image, index) => (
                        <Image key={index} src={image.src} alt={image.alt} width={150} height={150} className="rounded-lg object-cover cursor-grab" data-ai-hint={image.aiHint} draggable onDragStart={(e) => handleDragStart(e, image)}/>
                    ))}
                </div>
            </TabsContent>
            <TabsContent value="venueImages" className="mt-4 h-[calc(100vh-8rem)] overflow-y-auto">
                 <div className="grid grid-cols-2 gap-4">
                    {venueImages.map((image, index) => (
                        <Image key={index} src={image.src} alt={image.alt} width={150} height={150} className="rounded-lg object-cover cursor-grab" data-ai-hint={image.aiHint} draggable onDragStart={(e) => handleDragStart(e, image)} />
                    ))}
                </div>
            </TabsContent>
        </Tabs>
      </aside>
    </div>
  );
}
