import os
import csv

base_dir = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE"
script_dir = os.path.join(base_dir, "hfss_scripts_standalone")
os.makedirs(script_dir, exist_ok=True)

# All 19 OAT designs
designs = [
    # design_id, varied_param, level, Wf, Wt, a, h_sub, eps_r, tan_delta, Ls, Ws, t_metal, s_derived, p_fixed, save_as
    ("BASE-000-NOMINAL", "NONE", "nominal", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "BASE-000-NOMINAL"),
    ("OAT-001-Wf-LOW", "Wf", "low", 2.35, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-001-Wf-LOW"),
    ("OAT-001-Wf-HIGH", "Wf", "high", 2.45, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-001-Wf-HIGH"),
    ("OAT-002-Wt-LOW", "Wt", "low", 2.4, 2.95, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-002-Wt-LOW"),
    ("OAT-002-Wt-HIGH", "Wt", "high", 2.4, 3.05, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-002-Wt-HIGH"),
    ("OAT-003-a-LOW", "a", "low", 2.4, 3.0, 1.85, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.15, 2.0, "OAT-003-a-LOW"),
    ("OAT-003-a-HIGH", "a", "high", 2.4, 3.0, 1.95, 1.6, 6.0, 0.01, 56.25, 34.0, 0.001, 0.05, 2.0, "OAT-003-a-HIGH"),
    ("OAT-004-h_sub-LOW", "h_sub", "low", 2.4, 3.0, 1.90, 1.5, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-004-h_sub-LOW"),
    ("OAT-004-h_sub-HIGH", "h_sub", "high", 2.4, 3.0, 1.90, 1.7, 6.0, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-004-h_sub-HIGH"),
    ("OAT-005-eps_r-LOW", "eps_r", "low", 2.4, 3.0, 1.90, 1.6, 5.8, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-005-eps_r-LOW"),
    ("OAT-005-eps_r-HIGH", "eps_r", "high", 2.4, 3.0, 1.90, 1.6, 6.2, 0.01, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-005-eps_r-HIGH"),
    ("OAT-006-tan_delta-LOW", "tan_delta", "low", 2.4, 3.0, 1.90, 1.6, 6.0, 0.008, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-006-tan_delta-LOW"),
    ("OAT-006-tan_delta-HIGH", "tan_delta", "high", 2.4, 3.0, 1.90, 1.6, 6.0, 0.012, 56.25, 34.0, 0.001, 0.1, 2.0, "OAT-006-tan_delta-HIGH"),
    ("OAT-007-Ls-LOW", "Ls", "low", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 55.75, 34.0, 0.001, 0.1, 2.0, "OAT-007-Ls-LOW"),
    ("OAT-007-Ls-HIGH", "Ls", "high", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 56.75, 34.0, 0.001, 0.1, 2.0, "OAT-007-Ls-HIGH"),
    ("OAT-008-Ws-LOW", "Ws", "low", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 33.5, 0.001, 0.1, 2.0, "OAT-008-Ws-LOW"),
    ("OAT-008-Ws-HIGH", "Ws", "high", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 34.5, 0.001, 0.1, 2.0, "OAT-008-Ws-HIGH"),
    ("OAT-009-t_metal-LOW", "t_metal", "low", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.0008, 0.1, 2.0, "OAT-009-t_metal-LOW"),
    ("OAT-009-t_metal-HIGH", "t_metal", "high", 2.4, 3.0, 1.90, 1.6, 6.0, 0.01, 56.25, 34.0, 0.0012, 0.1, 2.0, "OAT-009-t_metal-HIGH"),
]

raw_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"
projects_dir = os.path.join(base_dir, "hfss_projects")
os.makedirs(projects_dir, exist_ok=True)

template = '''import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

# Use already-open project
oProject = oDesktop.GetActiveProject()
oDesktop.AddMessage("", "", 0, "PROJECT: " + oProject.GetName())

designs = oProject.GetTopDesignList()
oDesktop.AddMessage("", "", 0, "NUMBER OF DESIGNS: " + str(len(designs)))
oDesign = oProject.SetActiveDesign(designs[0])
oDesktop.AddMessage("", "", 0, "ACTIVE DESIGN: " + oDesign.GetName())

# Set design variables for {design_id}
variables = [
    ("Wf", "{Wf}mm"),
    ("Wt", "{Wt}mm"),
    ("a", "{a}mm"),
    ("h_sub", "{h_sub}mm"),
    ("eps_r", "{eps_r}"),
    ("tan_delta", "{tan_delta}"),
    ("Ls", "{Ls}mm"),
    ("Ws", "{Ws}mm"),
    ("t_metal", "{t_metal}mm"),
    ("s", "{s_derived}mm"),
    ("p", "{p_fixed}mm"),
]

for name, value in variables:
    try:
        oDesign.ChangeProperty([
            "NAME:AllTabs",
            ["NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                ["NAME:ChangedProps",
                    ["NAME:" + name, "Value:=", value]]]
        ])
        oDesktop.AddMessage("", "", 0, "SET " + name + " = " + value)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "WARNING: Could not set " + name + ": " + str(e))

# Analyze the design
oDesktop.AddMessage("", "", 0, "Starting simulation for {design_id}...")
try:
    oDesign.Analyze("Setup_S28")
    oDesktop.AddMessage("", "", 0, "Simulation complete for {design_id}")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "SIMULATION ERROR: " + str(e))

# Create Far Fields setup if not exists
try:
    rf_module = oDesign.GetModule("RadField")
    rf_module.InsertFarFieldSphereSetup(["NAME:3D",
        "UseCustomRadiationSurface:=", False,
        "ThetaStart:=", "0deg", "ThetaStop:=", "180deg", "ThetaStep:=", "5deg",
        "PhiStart:=", "0deg", "PhiStop:=", "360deg", "PhiStep:=", "5deg",
        "UseLocalCS:=", False])
    oDesktop.AddMessage("", "", 0, "Created Far Fields setup: 3D")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Far Fields setup: " + str(e))

# Export reports
rep = oDesign.GetModule("ReportSetup")
out_dir = r"{raw_dir}"

def safe_export(report_name, report_type, display_type, solution_name, sim_ctx, point_set, expressions, filepath):
    try:
        rep.CreateReport(report_name, report_type, display_type, solution_name, sim_ctx, point_set, expressions, [])
        rep.ExportToFile(report_name, filepath)
        oDesktop.AddMessage("", "", 0, "EXPORTED: " + filepath)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "EXPORT FAILED: " + filepath + " - " + str(e))

# Export S11 (Modal Solution Data)
safe_export(
    "S11_export", "Modal Solution Data", "Rectangular Plot",
    "Setup_S28 : Broad",
    ["Domain:=", "Sweep"],
    ["Freq:=", ["All"]],
    ["X Component:=", "Freq", "Y Component:=", ["dB(S(1,1))"]],
    out_dir + "/{design_id}_S11.csv"
)

# Export Realized Gain (Far Fields)
safe_export(
    "Gain_export", "Far Fields", "Rectangular Plot",
    "Setup_S28 : Broad",
    ["Context:=", "3D"],
    ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
    ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]],
    out_dir + "/{design_id}_Gain.csv"
)

# Export Radiation Efficiency (Far Fields)
safe_export(
    "Eff_export", "Far Fields", "Rectangular Plot",
    "Setup_S28 : Broad",
    ["Context:=", "3D"],
    ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
    ["X Component:=", "Freq", "Y Component:=", ["RadiationEfficiency"]],
    out_dir + "/{design_id}_Eff.csv"
)

# Try to save project as NEW name (original ourproject.aedt is NOT overwritten)
try:
    save_path = r"{save_path}"
    oProject.SaveAs(save_path, True)
    oDesktop.AddMessage("", "", 0, "Project saved as: " + save_path)
except Exception as e:
    oDesktop.AddMessage("", "", 0, "SAVE WARNING: " + str(e))

oDesktop.AddMessage("", "", 0, "All done for {design_id}!")
'''

for design in designs:
    design_id, varied_param, level, Wf, Wt, a, h_sub, eps_r, tan_delta, Ls, Ws, t_metal, s_derived, p_fixed, save_as = design
    
    content = template.format(
        design_id=design_id,
        Wf=Wf, Wt=Wt, a=a, h_sub=h_sub, eps_r=eps_r, tan_delta=tan_delta,
        Ls=Ls, Ws=Ws, t_metal=t_metal, s_derived=s_derived, p_fixed=p_fixed,
        raw_dir=raw_dir,
        save_path=os.path.join(projects_dir, save_as + ".aedt").replace("\\", "/")
    )
    
    script_path = os.path.join(script_dir, "run_" + design_id + ".py")
    with open(script_path, "w") as f:
        f.write(content)
    
    print("Created: " + script_path)

print("\nTotal standalone scripts created: " + str(len(designs)))
print("Location: " + script_dir)
print("\nIMPORTANT FIXES:")
print("1. Uses Setup_S28 : Broad (correct solution name)")
print("2. Uses ChangedProps (modifies existing variables)")
print("3. Creates Far Fields via oDesign.GetModule(\"RadField\").InsertFarFieldSphereSetup()")
print("4. Keep HFSS open with ourproject.aedt loaded")
print("5. Run one script at a time via Tools > Run Script")
