"use client";

import { useState, useEffect } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  MapPin,
  Upload,
  User,
  Users,
  Phone,
  Globe,
  Star,
  Loader2,
  Check,
} from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

interface Venue {
  name: string;
  address: string;
  phone?: string;
  website?: string;
  relative_cost?: string;
  images?: string[];
  rating?: number;
  user_ratings_total?: number;
}

const BOROUGHS = [
  { value: "Manhattan", label: "Manhattan" },
  { value: "Brooklyn", label: "Brooklyn" },
  { value: "Queens", label: "Queens" },
  { value: "The Bronx", label: "The Bronx" },
  { value: "Staten Island", label: "Staten Island" },
];

export default function VenuesClient() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [selectedEventType, setSelectedEventType] = useState("Wedding");
  const [selectedBorough, setSelectedBorough] = useState("Manhattan");
  const [guestCount, setGuestCount] = useState(50);
  const [venues, setVenues] = useState<Venue[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedVenue, setSelectedVenue] = useState<Venue | null>(null);

  useEffect(() => {
    const eventTypeParam = searchParams.get("eventType");
    const guestCountParam = searchParams.get("guestCount");

    if (eventTypeParam) {
      setSelectedEventType(eventTypeParam);
    }
    if (guestCountParam) {
      setGuestCount(parseInt(guestCountParam) || 50);
    }
  }, [searchParams]);

  const fetchVenues = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch("/api/venues", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          eventType: selectedEventType,
          city: "New York",
          borough: selectedBorough,
          guestCount: guestCount,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setVenues(data.recommendations || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch venues");
      console.error("Error fetching venues:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleVenueSelect = (venue: Venue) => {
    setSelectedVenue(venue);
    localStorage.setItem("selectedVenue", JSON.stringify(venue));
  };

  const handleNext = () => {
    if (selectedVenue) {
      router.push("/vibe");
    } else {
      alert("Please select a venue before proceeding");
    }
  };

  return (
    <div className="flex h-screen bg-background">
      <Sidebar />
      <main className="flex-1 flex flex-col p-8 overflow-y-auto">
        <div className="relative mb-4 mt-2">
          <div
            className="absolute inset-0 flex items-center"
            aria-hidden="true"
          >
            <div className="w-full border-t border-gray-300" />
          </div>
          <div className="relative flex justify-center">
            <span
              className="bg-background px-4 text-primary"
              style={{ fontFamily: "'Pacifico', cursive", fontSize: "2.5rem" }}
            >
              V
            </span>
          </div>
        </div>
        <div className="flex-1 flex flex-col items-center justify-center">
          <div className="w-full max-w-4xl text-center">
            <h1 className="text-3xl font-bold text-foreground mb-2">
              Let's find your venue
            </h1>
            <p className="text-muted-foreground mb-8">
              Select your event details to get venue recommendations
            </p>

            <Tabs defaultValue="recommendations" className="w-full">
              <TabsList className="grid w-full grid-cols-2 max-w-sm mx-auto bg-card border rounded-lg">
                <TabsTrigger value="address">Find by address</TabsTrigger>
                <TabsTrigger value="recommendations">
                  Recommendations
                </TabsTrigger>
              </TabsList>

              <TabsContent value="address">
                <Card className="mt-8 border-none shadow-none">
                  <CardContent className="p-0">
                    <div className="space-y-4 max-w-2xl mx-auto">
                      <div className="grid grid-cols-2 gap-4">
                        <div className="relative">
                          <User className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
                          <Input
                            type="text"
                            placeholder="New York"
                            className="pl-10 py-6"
                            value="New York"
                            disabled
                          />
                        </div>
                        <Select
                          value={selectedBorough}
                          onValueChange={setSelectedBorough}
                        >
                          <SelectTrigger className="py-6">
                            <SelectValue placeholder="Select borough" />
                          </SelectTrigger>
                          <SelectContent>
                            {BOROUGHS.map((borough) => (
                              <SelectItem
                                key={borough.value}
                                value={borough.value}
                              >
                                {borough.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      <div className="relative">
                        <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
                        <Input
                          type="text"
                          placeholder="Enter venue location"
                          className="pl-10 py-6"
                        />
                      </div>
                      <div className="relative flex items-center justify-center text-muted-foreground">
                        <div className="flex-grow border-t border-dashed"></div>
                        <span className="mx-4">or</span>
                        <div className="flex-grow border-t border-dashed"></div>
                      </div>
                      <div className="border-2 border-dashed rounded-lg p-12 flex flex-col items-center justify-center">
                        <Upload className="h-8 w-8 text-muted-foreground mb-2" />
                        <p className="text-sm text-muted-foreground">
                          Upload upto 3 images
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="recommendations">
                <Card className="mt-8 border-none shadow-none">
                  <CardContent className="p-0">
                    <div className="space-y-6 max-w-2xl mx-auto">
                      {/* Event Details Form */}
                      <div className="grid grid-cols-2 gap-4">
                        <div className="text-left">
                          <label className="text-sm font-medium text-muted-foreground mb-2 block">
                            Event Type
                          </label>
                          <div className="p-3 bg-gray-50 rounded-md border">
                            <span className="text-sm font-medium">
                              {selectedEventType}
                            </span>
                          </div>
                        </div>

                        <div className="text-left">
                          <label className="text-sm font-medium text-muted-foreground mb-2 block">
                            Borough
                          </label>
                          <Select
                            value={selectedBorough}
                            onValueChange={setSelectedBorough}
                          >
                            <SelectTrigger className="p-3 bg-gray-50 rounded-md border h-auto">
                              <SelectValue placeholder="Select borough" />
                            </SelectTrigger>
                            <SelectContent>
                              {BOROUGHS.map((borough) => (
                                <SelectItem
                                  key={borough.value}
                                  value={borough.value}
                                >
                                  {borough.label}
                                </SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                      </div>

                      <div className="text-left">
                        <label className="text-sm font-medium text-muted-foreground mb-2 block">
                          Number of Guests
                        </label>
                        <div className="p-3 bg-gray-50 rounded-md border">
                          <div className="flex items-center">
                            <Users className="h-4 w-4 text-muted-foreground mr-2" />
                            <span className="text-sm font-medium">
                              {guestCount} guests
                            </span>
                          </div>
                        </div>
                      </div>

                      <Button
                        onClick={fetchVenues}
                        disabled={loading}
                        className="w-full py-3 bg-gradient-to-r from-[#6A5ACD] to-[#BDB2FF] text-white"
                      >
                        {loading ? (
                          <>
                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                            Finding venues...
                          </>
                        ) : (
                          "Find Venues"
                        )}
                      </Button>

                      {error && (
                        <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
                          <p className="text-red-600 text-sm">{error}</p>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>

                {/* Venue Results */}
                {venues.length > 0 && (
                  <div className="mt-8">
                    <h3 className="text-lg font-semibold mb-4">
                      Venue Recommendations
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                      {venues.map((venue, index) => (
                        <Card
                          key={index}
                          className={`overflow-hidden cursor-pointer transition-all hover:shadow-lg group ${
                            selectedVenue?.name === venue.name
                              ? "ring-2 ring-purple-500"
                              : ""
                          }`}
                          onClick={() => handleVenueSelect(venue)}
                        >
                          <CardContent className="p-0">
                            <div className="relative w-full h-48 overflow-hidden">
                              {venue.images && venue.images.length > 0 ? (
                                <>
                                  {/* Main image (always visible) */}
                                  <Image
                                    src={venue.images[0]}
                                    alt={venue.name}
                                    width={300}
                                    height={200}
                                    className="w-full h-48 object-cover transition-transform duration-300 group-hover:scale-110"
                                  />

                                  {/* Hover overlay with all images */}
                                  <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-all duration-300 flex items-center justify-center opacity-0 group-hover:opacity-100">
                                    <div className="flex gap-3 p-6">
                                      {venue.images
                                        .slice(0, 3)
                                        .map((image, imgIndex) => (
                                          <div
                                            key={imgIndex}
                                            className="w-24 h-24 rounded-lg overflow-hidden border-2 border-white shadow-lg"
                                          >
                                            <Image
                                              src={image}
                                              alt={`${venue.name} image ${
                                                imgIndex + 1
                                              }`}
                                              width={96}
                                              height={96}
                                              className="w-full h-full object-cover"
                                            />
                                          </div>
                                        ))}
                                    </div>
                                  </div>
                                </>
                              ) : (
                                <div className="w-full h-48 bg-gray-200 flex items-center justify-center">
                                  <span className="text-gray-500">
                                    No image
                                  </span>
                                </div>
                              )}
                            </div>
                            <div className="p-4">
                              <div className="flex items-start justify-between mb-2">
                                <h3 className="font-semibold text-lg">
                                  {venue.name}
                                </h3>
                                {selectedVenue?.name === venue.name && (
                                  <Check className="h-5 w-5 text-purple-500 flex-shrink-0 ml-2" />
                                )}
                              </div>
                              <p className="text-sm text-muted-foreground mb-2">
                                {venue.address}
                              </p>

                              <div className="flex items-center justify-between mb-2">
                                {venue.rating && (
                                  <div className="flex items-center">
                                    <Star className="h-4 w-4 text-yellow-400 fill-current mr-1" />
                                    <span className="text-sm font-medium">
                                      {venue.rating}
                                    </span>
                                    {venue.user_ratings_total && (
                                      <span className="text-sm text-gray-500 ml-1">
                                        ({venue.user_ratings_total})
                                      </span>
                                    )}
                                  </div>
                                )}

                                {venue.relative_cost && (
                                  <div className="text-sm text-gray-600">
                                    {venue.relative_cost}
                                  </div>
                                )}
                              </div>

                              <div className="flex space-x-2">
                                {venue.phone && (
                                  <a
                                    href={`tel:${venue.phone}`}
                                    className="flex items-center text-sm text-blue-600 hover:text-blue-800"
                                    onClick={(e) => e.stopPropagation()}
                                  >
                                    <Phone className="h-4 w-4 mr-1" />
                                    Call
                                  </a>
                                )}

                                {venue.website && (
                                  <a
                                    href={venue.website}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center text-sm text-blue-600 hover:text-blue-800"
                                    onClick={(e) => e.stopPropagation()}
                                  >
                                    <Globe className="h-4 w-4 mr-1" />
                                    Website
                                  </a>
                                )}
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      ))}
                    </div>
                  </div>
                )}
              </TabsContent>
            </Tabs>

            <div className="flex justify-center gap-4 mt-12">
              <Link href="/guests">
                <Button
                  variant="outline"
                  size="lg"
                  className="px-12 py-6 text-lg"
                >
                  Back
                </Button>
              </Link>
              <Button
                size="lg"
                className="px-12 py-6 text-lg bg-gradient-to-r from-[#6A5ACD] to-[#BDB2FF] text-white"
                onClick={handleNext}
                disabled={!selectedVenue}
              >
                Next
              </Button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
