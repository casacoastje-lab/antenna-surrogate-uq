import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== STEP 1: Check Radiation folder ===")
try:
    children = oDesign.GetChildNames()
    oDesktop.AddMessage("", "", 0, "  Design children: " + str(children))
    
    # Get Radiation child
    rad = oDesign.GetChildObject("Radiation")
    if rad:
        rad_children = rad.GetChildNames()
        oDesktop.AddMessage("", "", 0, "  Radiation children: " + str(rad_children))
    else:
        oDesktop.AddMessage("", "", 0, "  Radiation folder not found")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 2: Check Setup_S28 properties ===")
try:
    oAnalysisSetup = oDesign.GetModule("AnalysisSetup")
    setups = oAnalysisSetup.GetSetups()
    oDesktop.AddMessage("", "", 0, "  Available setups: " + str(setups))
    
    # Get Setup_S28 details
    if "Setup_S28" in setups:
        # Try to get far field settings
        try:
            # Check if far field is enabled
            props = oDesign.GetProperties("Analysis", "Setup_S28")
            oDesktop.AddMessage("", "", 0, "  Setup_S28 properties: " + str(props))
        except Exception as e:
            oDesktop.AddMessage("", "", 0, "  GetProperties error: " + str(e))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 3: Try to enable Far Fields on Setup_S28 ===")
try:
    oAnalysisSetup = oDesign.GetModule("AnalysisSetup")
    
    # Edit Setup_S28 to include far fields
    setup_data = [
        "NAME:Setup_S28",
        "Frequency:=", "5.8GHz",
        "MaximumPasses:=", 15,
        "MinimumPasses:=", 2,
        "MinimumConvergedPasses:=", 2,
        "PercentRefinement:=", 20,
        "SMatrixMaxPasses:=", 10,
        "SMatrixMaxDeltaS:=", 0.02,
        "SMatrixMaxPassesAllFreq:=", 10,
        "SMatrixMaxDeltaSAllFreq:=", 0.02,
        "SMatrixMaxPassesAnyFreq:=", 10,
        "SMatrixMaxDeltaSAnyFreq:=", 0.02,
        "UseSMatrixConvergence:=", True,
        "SolveType:=", "Auto",
        "FrequencyVar:=", "p",
        ["NAME:FarFields",
            "InfiniteSphere1:=", True
        ]
    ]
    
    oAnalysisSetup.EditSetup("Setup_S28", setup_data)
    oDesktop.AddMessage("", "", 0, "  OK: Setup_S28 edited with FarFields")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  EditSetup error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 4: Re-run simulation ===")
try:
    oDesign.Analyze("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  Simulation complete!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Analyze error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 5: Try GetAntennaParameters ===")
try:
    oSolutions = oDesign.GetModule("Solutions")
    params = oSolutions.GetAntennaParameters("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  SUCCESS: " + str(params))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 6: Try Far Fields report ===")
try:
    oReport = oDesign.GetModule("ReportSetup")
    oReport.CreateReport(
        "GainExport",
        "Far Fields",
        "Rectangular Plot",
        "Setup_S28 : Broad",
        ["Context:=", "InfiniteSphere1"],
        ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
        ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]],
        []
    )
    
    import os
    out = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw/BASE-000-NOMINAL_Gain.csv"
    oReport.ExportToFile("GainExport", out)
    oDesktop.AddMessage("", "", 0, "  EXPORTED: " + out)
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE ===")
