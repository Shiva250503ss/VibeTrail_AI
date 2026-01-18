// TEST COMMENT
import React, { Suspense } from 'react';
import StoryboardGeneratorClient from '@/components/StoryboardGeneratorClient';

export default function StoryboardGeneratorPage() {
  return (
    <Suspense fallback={<p>Loading storyboard generator...</p>}>
      <StoryboardGeneratorClient />
    </Suspense>
  );
}