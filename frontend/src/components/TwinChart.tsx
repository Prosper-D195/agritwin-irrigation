interface PointSerie {
  label: string;
  humiditeH24: number;
  et0Mm: number;
  eauEconomiseeL: number;
}

interface Props {
  series: PointSerie[];
}

export function TwinChart({ series }: Props) {
  if (series.length === 0) {
    return (
      <section aria-label="Courbes jumeau numérique">
        <p>Aucune donnée de série disponible.</p>
      </section>
    );
  }

  return (
    <section aria-label="Courbes jumeau numérique">
      <h2>Courbes humidité H+24, ET0 et eau économisée</h2>
      <table>
        <thead>
          <tr>
            <th>Horodatage</th>
            <th>Humidité H+24 (%)</th>
            <th>ET0 (mm)</th>
            <th>Eau économisée (L)</th>
          </tr>
        </thead>
        <tbody>
          {series.map((point) => (
            <tr key={point.label}>
              <td>{point.label}</td>
              <td>{point.humiditeH24.toFixed(1)}</td>
              <td>{point.et0Mm.toFixed(1)}</td>
              <td>{point.eauEconomiseeL.toFixed(1)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}