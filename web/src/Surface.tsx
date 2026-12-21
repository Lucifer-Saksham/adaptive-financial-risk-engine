import { useState } from "react";
import { pct } from "./data";
export default function Surface({
  matrix,
  labels,
  title,
  axis,
}: {
  matrix: number[][];
  labels: string[];
  title: string;
  axis: string;
}) {
  const [angle, rotate] = useState(27),
    [flat, mode] = useState(false),
    [selected, select] = useState("");
  const lo = Math.min(...matrix.flat()),
    hi = Math.max(...matrix.flat());
  const height = (v: number) => (v - lo) / (hi - lo || 1);
  const project = (i: number, j: number) => {
    const a = (angle * Math.PI) / 180,
      x = (j / (matrix[i].length - 1) - 0.5) * 480,
      y = (i / (matrix.length - 1) - 0.5) * 210;
    return [
      350 + x * Math.cos(a) - y * Math.sin(a),
      225 +
        (x * Math.sin(a) + y * Math.cos(a)) * 0.37 -
        height(matrix[i][j]) * 100,
    ].join(",");
  };
  return (
    <section className="panel">
      <div className="line">
        <h2>{title}</h2>
        <button onClick={() => mode(!flat)}>
          {flat ? "3D surface" : "2D table"}
        </button>
      </div>
      <small>{axis}</small>
      {flat ? (
        <div className="scroll">
          <table>
            <tbody>
              {matrix.map((r, i) => (
                <tr key={i}>
                  <th>{labels[i]}</th>
                  {r.map((v, j) => (
                    <td key={j}>{pct(v)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <>
          <svg
            viewBox="0 0 700 350"
            className="mesh"
            aria-label={title}
            onPointerMove={(e) => {
              if (e.buttons === 1)
                rotate(Math.min(65, Math.max(-60, angle + e.movementX * 0.45)));
            }}
          >
            {matrix
              .slice(0, -1)
              .map((row, i) =>
                row
                  .slice(0, -1)
                  .map((v, j) => (
                    <polygon
                      key={i + "-" + j}
                      points={[
                        project(i, j),
                        project(i, j + 1),
                        project(i + 1, j + 1),
                        project(i + 1, j),
                      ].join(" ")}
                      stroke="var(--bg)"
                      strokeWidth=".9"
                      fill={
                        "hsl(" +
                        (v < 0 ? 10 : 159) +
                        " 47% " +
                        (24 + height(v) * 45) +
                        "%)"
                      }
                      onPointerEnter={() =>
                        select(labels[i] + " · " + (j + 1) + " / " + pct(v))
                      }
                    />
                  )),
              )}
          </svg>
          <div className="line">
            <label>
              Rotate{" "}
              <input
                aria-label="Rotate"
                type="range"
                min="-60"
                max="65"
                value={angle}
                onChange={(e) => rotate(+e.target.value)}
              />
            </label>
            <small>{selected || pct(lo) + " — " + pct(hi)}</small>
          </div>
        </>
      )}
    </section>
  );
}
