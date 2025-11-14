import { render, screen, fireEvent } from "@testing-library/react";
import { BrowserRouter } from "react-router-dom";

import Nav from "../components/Nav";

test("displays login link when not authenticated", () => {
  localStorage.removeItem("agrico_tokens");
  render(
    <BrowserRouter>
      <Nav />
    </BrowserRouter>
  );
  expect(screen.getByText(/Login/i)).toBeInTheDocument();
});

test("displays logout button when authenticated", () => {
  localStorage.setItem("agrico_tokens", JSON.stringify({ access_token: "demo" }));
  render(
    <BrowserRouter>
      <Nav />
    </BrowserRouter>
  );
  expect(screen.getByText(/Logout/i)).toBeInTheDocument();
  fireEvent.click(screen.getByText(/Logout/i));
  expect(localStorage.getItem("agrico_tokens")).toBeNull();
});
