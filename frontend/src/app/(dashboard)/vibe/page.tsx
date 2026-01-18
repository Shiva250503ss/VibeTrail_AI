import React, { Suspense } from 'react';
import VibeClient from '@/components/VibeClient';

export default function VibePage() {
  return (
    <Suspense fallback={<p>Loading vibe...</p>}>
      <VibeClient />
    </Suspense>
  );
}