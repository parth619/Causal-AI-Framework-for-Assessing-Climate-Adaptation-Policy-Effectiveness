import React, { useEffect, useState, useMemo } from 'react';
import { MapContainer, TileLayer, GeoJSON, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { useResearch } from '../../context/ResearchContext';
import { useTheme } from '../../context/ThemeContext';
import { apiClient } from '../../api/client';
import { District, CATEObservation } from '../../types';
import {
  MapPin,
  AlertCircle,
  RefreshCw,
  Info,
  TrendingDown,
  TrendingUp,
  Layers,
  ShieldCheck
} from 'lucide-react';
import { ErrorBoundary } from '../common/ErrorBoundary';
import { formatPercent, formatCI, formatNum } from '../../utils/format';

export type MapLayerMode =
  | 'cate'
  | 'treatment'
  | 'risk'
  | 'rainfall'
  | 'groundwater'
  | 'river_discharge'
  | 'flooded_area'
  | 'flood_damage'
  | 'policy_coverage'
  | 'vulnerability';

interface MapProps {
  onDistrictSelect?: (districtId: string) => void;
  colorMode?: MapLayerMode;
  selectedDistrictId?: string;
  layerDataById?: Record<string, any>;
}

// Controller component to pan/zoom map smoothly when selected district changes
const MapController: React.FC<{
  selectedDistrict?: District;
}> = ({ selectedDistrict }) => {
  const map = useMap();

  useEffect(() => {
    if (selectedDistrict && selectedDistrict.center_lat && selectedDistrict.center_lon) {
      map.flyTo([selectedDistrict.center_lat, selectedDistrict.center_lon], 8, {
        duration: 0.8,
      });
    }
  }, [selectedDistrict, map]);

  return null;
};

const MaharashtraMapInner: React.FC<MapProps> = ({
  onDistrictSelect,
  colorMode = 'cate',
  selectedDistrictId,
  layerDataById,
}) => {
  const {
    activeAnalysis,
    setSelectedDistrictId,
    selectedDistrictId: ctxDistrictId,
    districts: ctxDistricts,
  } = useResearch();
  const { isDark } = useTheme();

  const [districts, setDistricts] = useState<District[]>(ctxDistricts || []);
  const [geoData, setGeoData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [activeColorMode, setActiveColorMode] = useState<MapLayerMode>(colorMode);

  useEffect(() => {
    setActiveColorMode(colorMode);
  }, [colorMode]);

  const activeDistrictId = selectedDistrictId || ctxDistrictId;
  const activeDistrictObj = districts.find(
    (d) => d.district_id === activeDistrictId || d.district_name === activeDistrictId
  );

  // 1. Fetch District and GeoJSON GIS Data
  useEffect(() => {
    let isMounted = true;
    const fetchGIS = async () => {
      setLoading(true);
      setLoadError(null);
      try {
        const [gJson, distList] = await Promise.all([
          apiClient.getGeoJSON().catch((e) => {
            console.warn('Could not fetch GeoJSON boundaries:', e);
            return null;
          }),
          apiClient.getDistricts().catch((e) => {
            console.warn('Could not fetch district list:', e);
            return [];
          }),
        ]);
        if (isMounted) {
          setGeoData(gJson);
          if (distList && distList.length > 0) {
            setDistricts(distList);
          }
        }
      } catch (err: any) {
        if (isMounted) {
          console.error('Error fetching GIS data:', err);
          setLoadError(err.message || 'Failed to load GIS boundary data');
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    fetchGIS();
    return () => {
      isMounted = false;
    };
  }, []);

  // Map of district CATE values
  const districtCATEs = useMemo(() => {
    const map = new Map<string, CATEObservation>();
    if (activeAnalysis?.heterogeneous_effects) {
      activeAnalysis.heterogeneous_effects.forEach((eff) => {
        map.set(eff.district_id, eff);
      });
    }
    return map;
  }, [activeAnalysis]);

  const getDistrictCATE = (districtId: string): CATEObservation | undefined => {
    return districtCATEs.get(districtId);
  };

  // Color mapping logic (null/undefined always stays neutral slate, never 0)
  const getDistrictColor = (districtId: string): string => {
    const cate = getDistrictCATE(districtId);
    const dist = districts.find((d) => d.district_id === districtId);
    const lrec = layerDataById?.[districtId];
    const missingColor = isDark ? '#334155' : '#cbd5e1';

    if (activeColorMode === 'rainfall') {
      const v = lrec?.wris_actual_rainfall_mm;
      if (v === null || v === undefined) return missingColor;
      if (v >= 2500) return '#0f766e';
      if (v >= 1500) return '#0284c7';
      if (v >= 800) return '#38bdf8';
      return '#bae6fd';
    }
    if (activeColorMode === 'groundwater') {
      const v = lrec?.groundwater_level_m;
      if (v === null || v === undefined) return missingColor;
      if (v >= 9) return '#b45309';
      if (v >= 6) return '#f59e0b';
      if (v >= 3) return '#0ea5e9';
      return '#10b981';
    }
    if (activeColorMode === 'river_discharge') {
      const v = lrec?.river_discharge_mean_m3s_v2;
      if (v === null || v === undefined) return missingColor;
      if (v >= 200) return '#1d4ed8';
      if (v >= 50) return '#0284c7';
      if (v >= 10) return '#38bdf8';
      return '#7dd3fc';
    }
    if (activeColorMode === 'flooded_area') {
      const v = lrec?.corrected_pct_flooded_area;
      if (v === null || v === undefined) return missingColor;
      if (v >= 1.5) return '#be123c';
      if (v >= 0.75) return '#ea580c';
      if (v >= 0.25) return '#f59e0b';
      return '#10b981';
    }
    if (activeColorMode === 'flood_damage') {
      return missingColor; // DATA NOT AVAILABLE (0/720 in v2.0.0)
    }
    if (activeColorMode === 'policy_coverage') {
      const c = lrec?.verified_implemented_policy_count;
      if (c === null || c === undefined) return missingColor;
      if (c >= 6) return '#065f46';
      if (c >= 4) return '#059669';
      if (c >= 1) return '#34d399';
      return '#94a3b8';
    }
    if (activeColorMode === 'vulnerability' || activeColorMode === 'risk') {
      const risk = lrec?.historical_flood_risk || dist?.historical_flood_risk || 'Moderate';
      if (risk === 'Very High') return '#e11d48';
      if (risk === 'High') return '#ea580c';
      if (risk === 'Moderate-High') return '#f59e0b';
      if (risk === 'Moderate') return '#0284c7';
      return '#10b981';
    }
    if (activeColorMode === 'cate') {
      if (!cate || cate.cate_estimate === undefined || cate.cate_estimate === null) {
        return missingColor;
      }
      const val = cate.cate_estimate;
      if (val < -10) return '#059669';
      if (val < -2) return '#0284c7';
      if (val <= 2) return '#eab308';
      if (val <= 10) return '#ea580c';
      return '#dc2626';
    }
    // treatment
    const isTreated = cate ? cate.treatment_status === 1 : false;
    return isTreated ? '#0284c7' : (isDark ? '#475569' : '#94a3b8');
  };

  // GeoJSON Polygon Styling
  const styleFeature = (feature: any) => {
    const distId = feature?.properties?.district_id || feature?.id || '';
    const isSelected = distId === activeDistrictId;

    return {
      fillColor: getDistrictColor(distId),
      weight: isSelected ? 3 : 1.2,
      opacity: 1,
      color: isSelected ? '#0284c7' : (isDark ? '#1e293b' : '#94a3b8'),
      fillOpacity: isSelected ? 0.85 : 0.65,
      className: 'transition-all duration-200 cursor-pointer',
    };
  };

  // Feature interactions (Hover tooltip, click popup, selection)
  const onEachFeature = (feature: any, layer: L.Layer) => {
    if (!feature) return;
    const distId = feature.properties?.district_id || feature.id || '';
    const distName = feature.properties?.district_name || distId;
    const division = feature.properties?.division || 'Maharashtra';
    const risk = feature.properties?.historical_flood_risk || 'Moderate';
    const cate = getDistrictCATE(distId);

    const isNum = (v: any) => typeof v === 'number' && Number.isFinite(v);
    const hasCATE = cate && isNum(cate.cate_estimate);
    const isBeneficial = hasCATE && (cate.cate_estimate ?? 0) < 0;
    const isAdverse = hasCATE && (cate.cate_estimate ?? 0) > 0;

    const withPolicy = cate?.observed_outcome;
    const withoutPolicy = cate?.counterfactual_outcome;

    // Hover effects
    layer.on({
      click: () => {
        if (onDistrictSelect) {
          onDistrictSelect(distId);
        } else if (setSelectedDistrictId) {
          setSelectedDistrictId(distId);
        }
      },
      mouseover: (e: L.LeafletMouseEvent) => {
        const l = e.target;
        l.setStyle({
          weight: 2.5,
          color: isDark ? '#f8fafc' : '#0f172a',
          fillOpacity: 0.85,
        });
      },
      mouseout: (e: L.LeafletMouseEvent) => {
        const l = e.target;
        l.setStyle(styleFeature(feature));
      },
    });

    const textColor = isDark ? '#f8fafc' : '#0f172a';
    const subtextColor = isDark ? '#cbd5e1' : '#475569';
    const mutedColor = isDark ? '#94a3b8' : '#64748b';
    const cardBg = isDark ? 'rgba(15, 23, 42, 0.85)' : 'rgba(241, 245, 249, 0.95)';
    const cardBorder = isDark ? '#334155' : '#cbd5e1';

    // Rich popup content showing actual causal policy outcomes
    const popupContent = `
      <div style="font-family: system-ui, -apple-system, sans-serif; min-width: 220px; padding: 2px;">
        <div style="font-size: 10px; font-weight: 700; color: #0284c7; text-transform: uppercase; letter-spacing: 0.05em; font-family: monospace;">
          ${distId} • ${division} Division
        </div>
        <div style="font-size: 16px; font-weight: 800; color: ${textColor}; margin-top: 2px;">
          ${distName}
        </div>
        
        <div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid ${cardBorder}; font-size: 11px; color: ${subtextColor};">
          <div>Historical Risk: <strong style="color: ${textColor};">${risk}</strong></div>
          <div>Policy Exposure: <strong style="color: #0284c7;">${cate?.treatment_status === 1 ? 'Active (T=1)' : 'Baseline (T=0)'}</strong></div>
        </div>

        ${
          hasCATE
            ? `
          <div style="margin-top: 8px; padding: 8px; background: ${cardBg}; border-radius: 8px; border: 1px solid ${cardBorder};">
            <div style="font-size: 10px; color: ${mutedColor}; text-transform: uppercase; font-weight: 600;">Estimated Policy Effect</div>
            <div style="font-size: 18px; font-weight: 800; color: ${isBeneficial ? '#059669' : isAdverse ? '#dc2626' : '#d97706'}; font-family: monospace; margin-top: 2px;">
              ${(cate.cate_estimate ?? 0) > 0 ? '+' : ''}${cate.cate_estimate?.toFixed(2)}%
            </div>
            <div style="font-size: 10px; color: ${mutedColor}; font-family: monospace;">
              95% CI: [${isNum(cate.ci_lower) ? cate.ci_lower?.toFixed(1) : '–'}, ${isNum(cate.ci_upper) ? cate.ci_upper?.toFixed(1) : '–'}]
            </div>
            ${
              withPolicy !== undefined && withoutPolicy !== undefined
                ? `
              <div style="margin-top: 6px; font-size: 10px; color: ${subtextColor}; display: flex; justify-content: space-between;">
                <span>With Policy: <strong>${Number(withPolicy).toFixed(1)}</strong></span>
                <span>Without: <strong>${Number(withoutPolicy).toFixed(1)}</strong></span>
              </div>
            `
                : ''
            }
            <div style="margin-top: 6px; font-size: 10px; font-weight: 600; color: ${isBeneficial ? '#059669' : isAdverse ? '#dc2626' : '#d97706'};">
              ${
                isBeneficial
                  ? '✓ Beneficial Effect (Damage Mitigated)'
                  : isAdverse
                  ? '⚠ Adverse Effect (Damage Increased)'
                  : 'Neutral Effect'
              }
            </div>
          </div>
        `
            : `
          <div style="margin-top: 6px; font-size: 11px; color: ${mutedColor}; font-style: italic;">
            Baseline observational record. Run causal model to view dynamic policy effect.
          </div>
        `
        }

        <div style="margin-top: 8px; font-size: 10px; color: #0284c7; font-weight: 600; text-align: right;">
          Click to inspect in dashboard →
        </div>
      </div>
    `;

    layer.bindPopup(popupContent, {
      className: 'custom-leaflet-popup',
      maxWidth: 280,
    });

    // Lightweight hover tooltip
    layer.bindTooltip(
      `
      <div style="font-size: 11px; font-weight: 700; color: ${textColor}; font-family: system-ui, sans-serif;">
        ${distName} ${hasCATE ? `(${(cate.cate_estimate ?? 0) > 0 ? '+' : ''}${cate.cate_estimate?.toFixed(1)}%)` : ''}
      </div>
      `,
      { sticky: true, className: 'custom-map-tooltip' }
    );
  };

  const cartoApiKey = import.meta.env.VITE_CARTO_API_KEY;
  const tileUrl = cartoApiKey
    ? isDark
      ? `https://basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png?key=${cartoApiKey}`
      : `https://basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png?key=${cartoApiKey}`
    : 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';

  return (
    <div className="w-full h-full min-h-[420px] rounded-3xl overflow-hidden border border-slate-200 dark:border-slate-800 relative bg-slate-100 dark:bg-slate-950 shadow-lg dark:shadow-2xl flex flex-col transition-colors duration-200">
      {/* Top Floating Controls & Color Mode Selector */}
      <div className="absolute top-4 left-4 z-[400] flex items-center gap-2 flex-wrap pointer-events-auto">
        <div className="bg-white/95 dark:bg-slate-900/90 backdrop-blur-md px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700/80 text-xs font-mono font-bold text-sky-600 dark:text-sky-400 flex items-center gap-2 shadow-md">
          <MapPin className="w-3.5 h-3.5" />
          <span>Maharashtra 36 Districts GIS</span>
        </div>

        <div className="flex items-center bg-white/95 dark:bg-slate-900/90 backdrop-blur-md p-1 rounded-xl border border-slate-200 dark:border-slate-700/80 text-xs shadow-md">
          <button
            type="button"
            onClick={() => setActiveColorMode('cate')}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeColorMode === 'cate'
                ? 'bg-sky-600 text-white shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200'
            }`}
          >
            Policy Effect
          </button>
          <button
            type="button"
            onClick={() => setActiveColorMode('treatment')}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeColorMode === 'treatment'
                ? 'bg-sky-600 text-white shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200'
            }`}
          >
            Status
          </button>
          <button
            type="button"
            onClick={() => setActiveColorMode('risk')}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeColorMode === 'risk'
                ? 'bg-sky-600 text-white shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200'
            }`}
          >
            Flood Risk
          </button>
        </div>
      </div>

      {/* Floating Map Legend in Top Right */}
      <div className="absolute top-4 right-4 z-[400] bg-white/95 dark:bg-slate-900/90 backdrop-blur-md p-3.5 rounded-2xl border border-slate-200 dark:border-slate-700/80 text-xs shadow-xl space-y-2 pointer-events-auto max-w-[220px]">
        <div className="font-bold text-slate-800 dark:text-slate-200 text-[11px] uppercase tracking-wider font-mono flex items-center justify-between">
          <span>
            {activeColorMode === 'cate'
              ? 'Policy Mitigation'
              : activeColorMode === 'treatment'
              ? 'Policy Status'
              : 'Historical Risk'}
          </span>
          <Info className="w-3.5 h-3.5 text-sky-500 dark:text-sky-400" />
        </div>

        {activeColorMode === 'cate' && (
          <div className="space-y-1.5 text-[11px]">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-emerald-600 shrink-0"></span>
              <span className="text-emerald-700 dark:text-emerald-300 font-medium">Beneficial (&lt; -10%)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-sky-600 shrink-0"></span>
              <span className="text-sky-700 dark:text-sky-300 font-medium">Mild (0% to -10%)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-yellow-500 shrink-0"></span>
              <span className="text-yellow-700 dark:text-yellow-300 font-medium">Neutral (0%)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-rose-600 shrink-0"></span>
              <span className="text-rose-700 dark:text-rose-300 font-medium">Adverse (&gt; 0%)</span>
            </div>
          </div>
        )}

        {activeColorMode === 'treatment' && (
          <div className="space-y-1.5 text-[11px]">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-sky-600 shrink-0"></span>
              <span className="text-slate-700 dark:text-slate-300">Policy Active (T = 1)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-slate-400 dark:bg-slate-600 shrink-0"></span>
              <span className="text-slate-700 dark:text-slate-300">Policy Inactive (T = 0)</span>
            </div>
          </div>
        )}

        {activeColorMode === 'risk' && (
          <div className="space-y-1.5 text-[11px]">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-rose-600 shrink-0"></span>
              <span className="text-slate-700 dark:text-slate-300">Very High Risk</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-amber-500 shrink-0"></span>
              <span className="text-slate-700 dark:text-slate-300">High / Moderate</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded bg-emerald-500 shrink-0"></span>
              <span className="text-slate-700 dark:text-slate-300">Low Risk</span>
            </div>
          </div>
        )}
      </div>

      {/* Main Leaflet + OpenStreetMap Map Container */}
      <div className="w-full h-full min-h-[420px] flex-1 rounded-3xl overflow-hidden relative">
        {loading ? (
          <div className="w-full h-full min-h-[420px] flex flex-col items-center justify-center gap-2 text-slate-500 dark:text-slate-400 text-xs bg-slate-100 dark:bg-slate-950">
            <RefreshCw className="w-6 h-6 text-sky-500 animate-spin" />
            <span className="font-semibold">Loading Maharashtra GIS Boundaries...</span>
          </div>
        ) : geoData ? (
          <MapContainer
            center={[19.35, 76.2]}
            zoom={6.8}
            scrollWheelZoom={false}
            className="w-full h-full min-h-[420px]"
            attributionControl={true}
          >
            {/* OpenStreetMap / CartoDB Base Layer (Light vs Dark) */}
            <TileLayer
              key={`tile-${isDark ? 'dark' : 'light'}`}
              url={tileUrl}
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
              maxZoom={18}
            />

            {/* Dynamic GeoJSON District Polygons */}
            <GeoJSON
              key={`${activeColorMode}-${activeDistrictId}-${activeAnalysis?.run_id || 'default'}-${districts.length}-${isDark ? 'dark' : 'light'}-${Object.keys(layerDataById || {}).length}`}
              data={geoData}
              style={styleFeature}
              onEachFeature={onEachFeature}
            />

            {/* Map Pan/Zoom Controller */}
            <MapController selectedDistrict={activeDistrictObj} />
          </MapContainer>
        ) : (
          <div className="w-full h-full min-h-[420px] flex flex-col items-center justify-center text-slate-500 dark:text-slate-400 text-xs gap-2 bg-slate-100 dark:bg-slate-950 p-6 text-center">
            <AlertCircle className="w-6 h-6 text-amber-500" />
            <span>Map boundary data unavailable.</span>
            {loadError && <span className="text-[11px] text-slate-500">{loadError}</span>}
          </div>
        )}
      </div>

      {/* Bottom Status Bar */}
      <div className="bg-white/95 dark:bg-slate-950/90 border-t border-slate-200 dark:border-slate-800/80 px-4 py-2.5 flex items-center justify-between text-xs font-mono text-slate-500 dark:text-slate-400">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span>
            Selected District:{' '}
            <strong className="text-slate-800 dark:text-slate-200">
              {activeDistrictObj?.district_name || activeDistrictId || 'Click any district to inspect'}
            </strong>
          </span>
        </div>
        <span className="text-[11px] text-slate-500 dark:text-slate-400">36 Districts Active • OpenStreetMap</span>
      </div>
    </div>
  );
};

export const MaharashtraMap: React.FC<MapProps> = (props) => {
  return (
    <ErrorBoundary
      fallbackTitle="Map visualization could not be loaded"
      fallbackMessage="District statistical tables and causal analysis remain fully operational."
    >
      <MaharashtraMapInner {...props} />
    </ErrorBoundary>
  );
};
