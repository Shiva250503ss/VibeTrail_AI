import React, { Suspense } from 'react';
import RecommendationsClient from '@/components/RecommendationsClient';

export default function RecommendationsPage() {
  return (
    <Suspense fallback={<p>Loading recommendations...</p>}>
      <RecommendationsClient />
    </Suspense>
  );
}