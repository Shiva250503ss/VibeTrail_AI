'use client';

import { useState } from 'react';
import { Sidebar } from '@/components/layout/sidebar';
import { Button } from '@/components/ui/button';
import { ArrowLeft } from 'lucide-react';
import Link from 'next/link';
import Image from 'next/image';

const scenesData = [
  {
    title: 'Ceremony',
    mainImage: 'https://placehold.co/400x300.png',
    aiHint: 'ceremony',
    vibeImages: Array(5).fill({ src: 'https://placehold.co/100x100.png', aiHint: 'vibe' }),
  },
  {
    title: 'Cocktail Hour',
    mainImage: 'https://placehold.co/400x300.png',
    aiHint: 'cocktail hour',
    vibeImages: Array(5).fill({ src: 'https://placehold.co/100x100.png', aiHint: 'vibe' }),
  },
  {
    title: 'Reception',
    mainImage: 'https://placehold.co/400x300.png',
    aiHint: 'reception',
    vibeImages: Array(5).fill({ src: 'https://placehold.co/100x100.png', aiHint: 'vibe' }),
  },
];


const LoadingSpinner = () => (
    <svg className="animate-spin h-8 w-8 text-primary" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
    </svg>
);


export default function StoryboardGeneratorClient() {
    
  return (
    <div className="flex h-screen bg-background">
      <Sidebar />
      <main className="flex-1 flex flex-col p-6 overflow-y-auto">
        <header className="flex items-center gap-4 mb-6">
          <Link href="/scene-selection">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <h1 className="text-2xl font-semibold">Your Storyboard</h1>
        </header>

        <div className="flex-1 flex flex-col items-center justify-center space-y-8">
            <div className="flex justify-center gap-8 w-full">
                {scenesData.map((scene, index) => (
                    <div key={index} className="flex flex-col items-center space-y-4">
                        <h2 className="text-xl font-semibold">{scene.title}</h2>
                        <div className="relative w-[300px] h-[225px] bg-muted/50 rounded-lg overflow-hidden flex items-center justify-center">
                            <Image src={scene.mainImage} alt={scene.title} layout="fill" objectFit="cover" className="opacity-30 blur-sm" data-ai-hint={scene.aiHint} />
                            <div className="absolute inset-0 flex items-center justify-center">
                               <LoadingSpinner />
                            </div>
                        </div>
                        <div className="flex gap-2">
                            {scene.vibeImages.map((vibe, i) => (
                                <Image key={i} src={vibe.src} alt={`Vibe ${i+1}`} width={50} height={50} className="rounded-md object-cover" data-ai-hint={vibe.aiHint} />
                            ))}
                        </div>
                    </div>
                ))}
            </div>

            <p className="text-muted-foreground text-center max-w-md">
                You will need to log in to view and edit storyboards and trailers!
            </p>
        </div>

      </main>
    </div>
  );
}
