import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { App } from "../src/App";

vi.mock("leaflet", () => ({
  default: {
    map: vi.fn(() => ({
      setView: vi.fn().mockReturnThis(),
      remove: vi.fn(),
      fitBounds: vi.fn(),
    })),
    tileLayer: vi.fn(() => ({
      addTo: vi.fn(),
    })),
    geoJSON: vi.fn(() => ({
      addTo: vi.fn().mockReturnThis(),
      remove: vi.fn(),
      getBounds: vi.fn(() => ({ isValid: () => false })),
    })),
  },
}));

describe("App (T08 à T10)", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("T08 : affiche l'état vide initial puis une décision après évaluation", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          parcelle_id: 1,
          action: "ARROSER",
          duree_sec: 300,
          humidite_predite_h24_pct: 25.4,
          eau_economisee_l: 0,
          statut_capteur: "EN_LIGNE",
          justification: "Sol sec et fenêtre fraîche.",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } }
      )
    );

    render(<App />);
    expect(screen.getByText(/Aucune décision évaluée/i)).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: /Évaluer l'irrigation/i }));

    await waitFor(() => {
      expect(screen.getByText("ARROSER")).toBeDefined();
    });
  });

  it("T09 : affiche l'erreur 401 si la clé API est rejetée", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "Invalid API key" }), { status: 401 })
    );

    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /Évaluer l'irrigation/i }));

    await waitFor(() => {
      expect(screen.getByRole("alert").textContent).toContain("401");
    });
  });

  it("T10 : affiche l'erreur 422 si le payload est invalide", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "Validation error" }), { status: 422 })
    );

    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /Évaluer l'irrigation/i }));

    await waitFor(() => {
      expect(screen.getByRole("alert").textContent).toContain("422");
    });
  });
});