import { people, type Person } from "./discovery/data";
const me: Person = {
  id: "me",
  name: "Demo founder",
  role: "Founder",
  company: "My venture",
  city: "India",
  bio: "Edit this local profile to try the founder dashboard.",
  industry: "Technology",
  tag: "Entrepreneurship",
  stage: "Pre-seed",
  pic: "",
  source: "",
  photoSource: "",
};
export const initial = {
  people,
  me,
  saved: [] as string[],
  sent: [] as string[],
  connected: [] as string[],
  requests: [] as string[],
  threads: {} as Record<string, string[]>,
  jobs: [
    {
      title: "Technical co-founder",
      id: "demo-1",
      company: "Demo venture A",
      description:
        "Practice submitting a pitch for a technical co-founder role. Fictional listing.",
      type: "Co-founder",
      location: "Remote",
    },
    {
      title: "Product designer",
      id: "demo-2",
      company: "Demo venture B",
      description: "Practice applying to a design role. Fictional listing.",
      type: "Contract",
      location: "Remote",
    },
    {
      title: "Frontend engineer",
      id: "demo-3",
      company: "Demo venture C",
      description:
        "Practice applying to a React and TypeScript role. Fictional listing.",
      type: "Full-time",
      location: "Remote",
    },
  ],
  applications: [] as { job: string; pitch: string; status: string }[],
  alerts: [] as string[],
  read: true,
  verification: "Unverified",
  reports: [] as string[],
  active: true,
  unread: false,
};
