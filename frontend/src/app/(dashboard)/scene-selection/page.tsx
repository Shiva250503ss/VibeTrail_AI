import React, { Suspense } from 'react';
import SceneSelectionClient from '@/components/SceneSelectionClient';

export default function SceneSelectionPage() {
  return (
    <Suspense fallback={<p>Loading...</p>}>
      <SceneSelectionClient />
    </Suspense>
  );
}