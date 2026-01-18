import React, { Suspense } from 'react';
import GuestsClient from '@/components/GuestsClient';

export default function GuestsPage() {
  return (
    <Suspense fallback={<p>Loading...</p>}>
      <GuestsClient />
    </Suspense>
  );
}