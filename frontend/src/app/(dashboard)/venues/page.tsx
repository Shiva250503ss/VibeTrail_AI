import React, { Suspense } from 'react';
import VenuesClient from '@/components/VenuesClient';

export default function VenuesPage() {
  return (
    <Suspense fallback={<p>Loading venues...</p>}>
      <VenuesClient />
    </Suspense>
  );
}