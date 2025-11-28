import React, { useEffect, useState } from "react";
import { apiFetch } from "../api";

export default function VesselList({ token }) {
  const [vessels, setVessels] = useState([]);
  const [imo, setImo] = useState("");
  const [name, setName] = useState("");
  const [lat, setLat] = useState("");
  const [lon, setLon] = useState("");

  async function load() {
    try {
      const data = await apiFetch("/vessels/", "GET", token);
      setVessels(data);
    } catch (err) {
      alert("Failed to load vessels: " + JSON.stringify(err.data || err));
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function addVessel(e) {
    e.preventDefault();
    try {
      const body = { imo, name, last_lat: lat || null, last_lon: lon || null, last_reported: new Date().toISOString() };
      const data = await apiFetch("/vessels/", "POST", token, body);
      alert(JSON.stringify(data));
      setImo(""); setName(""); setLat(""); setLon("");
      load();
    } catch (err) {
      alert("Failed to add vessel: " + JSON.stringify(err.data || err));
    }
  }

  return (
    <div>
      <h3>Vessels</h3>
      <button onClick={load}>Reload</button>
      <table border="1" cellPadding="6" style={{ marginTop: 8 }}>
        <thead><tr><th>Name</th><th>IMO</th><th>Lat</th><th>Lon</th><th>Last</th></tr></thead>
        <tbody>
          {vessels && vessels.map(v => (
            <tr key={v.id}>
              <td>{v.name}</td>
              <td>{v.imo}</td>
              <td>{v.last_lat ?? "-"}</td>
              <td>{v.last_lon ?? "-"}</td>
              <td>{v.last_reported ?? "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h4 style={{ marginTop: 12 }}>Add Vessel</h4>
      <form onSubmit={addVessel}>
        <div><input placeholder="IMO" value={imo} onChange={e => setImo(e.target.value)} /></div>
        <div><input placeholder="Name" value={name} onChange={e => setName(e.target.value)} /></div>
        <div><input placeholder="lat" value={lat} onChange={e => setLat(e.target.value)} /></div>
        <div><input placeholder="lon" value={lon} onChange={e => setLon(e.target.value)} /></div>
        <div style={{ marginTop: 8 }}><button type="submit">Add</button></div>
      </form>
    </div>
  );
}
