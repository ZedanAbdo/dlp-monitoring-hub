import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { getCurrentUser } from "../api";
import type { CurrentUser } from "../types";

type CurrentUserContextValue = {
  user: CurrentUser | null;
  loading: boolean;
  error: string;
};

const CurrentUserContext = createContext<CurrentUserContextValue | undefined>(undefined);

export function CurrentUserProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadCurrentUser() {
      setLoading(true);
      setError("");
      try {
        const response = await getCurrentUser();
        setUser(response);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load current user");
      } finally {
        setLoading(false);
      }
    }

    void loadCurrentUser();
  }, []);

  return <CurrentUserContext.Provider value={{ user, loading, error }}>{children}</CurrentUserContext.Provider>;
}

export function useCurrentUser() {
  const context = useContext(CurrentUserContext);
  if (!context) {
    throw new Error("useCurrentUser must be used within a CurrentUserProvider");
  }
  return context;
}
