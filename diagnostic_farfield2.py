import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== STEP 1: Get AnalysisSetup module ===")
try:
    oAnalysisSetup = oDesign.GetModule("AnalysisSetup")
    oDesktop.AddMessage("", "", 0, "  OK: AnalysisSetup module obtained")
    
    # List ALL methods
    methods = [m for m in dir(oAnalysisSetup) if not m.startswith('_')]
    oDesktop.AddMessage("", "", 0, "  All methods: " + ", ".join(methods))
    
    # Get setups
    try:
        setups = oAnalysisSetup.GetSetups()
        oDesktop.AddMessage("", "", 0, "  Setups: " + str(setups))
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  GetSetups error: " + str(e))
        
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 2: Try Solutions.GetAntennaParameters ===")
try:
    oSolutions = oDesign.GetModule("Solutions")
    oDesktop.AddMessage("", "", 0, "  OK: Solutions module obtained")
    
    # List ALL methods
    methods = [m for m in dir(oSolutions) if not m.startswith('_')]
    oDesktop.AddMessage("", "", 0, "  All methods: " + ", ".join(methods))
    
    # Try GetAntennaParameters
    try:
        # This might need specific arguments
        params = oSolutions.GetAntennaParameters()
        oDesktop.AddMessage("", "", 0, "  GetAntennaParameters result: " + str(params))
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  GetAntennaParameters() error: " + str(e))
        # Try with arguments
        try:
            params = oSolutions.GetAntennaParameters("", "")
            oDesktop.AddMessage("", "", 0, "  GetAntennaParameters('','') result: " + str(params))
        except Exception as e2:
            oDesktop.AddMessage("", "", 0, "  GetAntennaParameters('','') error: " + str(e2))
            
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 3: Try to add Far Field setup via AnalysisSetup ===")
try:
    oAnalysisSetup = oDesign.GetModule("AnalysisSetup")
    
    # Try InsertFarFieldSphereSetup
    try:
        ff_data = [
            "NAME:FarFieldSetup",
            "UseLocalCS:=", False,
            ["NAME:Theta",
                "Start:=", "0deg",
                "Stop:=", "180deg",
                "Step:=", "5deg"
            ],
            ["NAME:Phi",
                "Start:=", "0deg",
                "Stop:=", "360deg",
                "Step:=", "5deg"
            ]
        ]
        oAnalysisSetup.InsertFarFieldSphereSetup(ff_data)
        oDesktop.AddMessage("", "", 0, "  OK: Far Field setup created!")
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  InsertFarFieldSphereSetup error: " + str(e))
        
        # Try alternative: EditSetup to add far field to existing setup
        try:
            # Get existing setup properties
            setup_props = [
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
                "FrequencyVar:=", "p"
            ]
            oAnalysisSetup.EditSetup("Setup_S28", setup_props)
            oDesktop.AddMessage("", "", 0, "  OK: Setup edited")
        except Exception as e2:
            oDesktop.AddMessage("", "", 0, "  EditSetup error: " + str(e2))

except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 4: Try ReportSetup to create Far Fields report ===")
try:
    oReport = oDesign.GetModule("ReportSetup")
    
    # List all report creation methods
    methods = [m for m in dir(oReport) if 'Create' in m or 'Far' in m or 'Export' in m]
    oDesktop.AddMessage("", "", 0, "  Report methods: " + ", ".join(methods))
    
    # Try CreateReport with different parameters
    try:
        oReport.CreateReport(
            "TestFarField",
            "Far Fields",
            "Rectangular Plot",
            "Setup_S28 : Broad",
            ["Context:=", "3D"],
            ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
            ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]],
            []
        )
        oDesktop.AddMessage("", "", 0, "  OK: Far Fields report created!")
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  CreateReport Far Fields error: " + str(e))
        
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DIAGNOSTIC COMPLETE ===")
