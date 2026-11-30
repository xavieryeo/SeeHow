import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "../src/styles.css";
import { Showcase } from "./Showcase";

const root = document.getElementById("root");
if (!root) throw new Error("Showcase root is missing.");

createRoot(root).render(
  <StrictMode>
    <Showcase />
  </StrictMode>,
);
