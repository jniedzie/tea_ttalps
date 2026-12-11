#include "ArgsManager.hpp"
#include "ConfigManager.hpp"
#include "CutFlowManager.hpp"
#include "Event.hpp"
#include "EventReader.hpp"
#include "HistogramsFiller.hpp"
#include "HistogramsHandler.hpp"
#include "TTAlpsHistogramFiller.hpp"
#include "TTAlpsObjectsManager.hpp"
#include "UserExtensionsHelpers.hpp"

using namespace std;

int main(int argc, char **argv) {
  vector<string> requiredArgs = {"config"};
  vector<string> optionalArgs = {"input_path", "output_hists_path"};
  auto args = make_unique<ArgsManager>(argc, argv, requiredArgs, optionalArgs);
  ConfigManager::Initialize(args);

  info() << "Creating objects..." << endl;
  auto eventReader = make_shared<EventReader>();
  auto cutFlowManager = make_shared<CutFlowManager>(eventReader);
  auto histogramsHandler = make_shared<HistogramsHandler>();
  auto histogramFiller = make_unique<HistogramsFiller>(histogramsHandler);
  auto ttalpsHistogramsFiller = make_unique<TTAlpsHistogramFiller>(histogramsHandler);
  auto ttAlpsCuts = make_unique<TTAlpsCuts>();
  auto ttalpsObjectsManager = make_unique<TTAlpsObjectsManager>();

  bool runDefaultHistograms, runLLPTriggerHistograms, runMETxyHistograms;
  bool runLooseMuonsHistograms, runDimuonVertexCollectionHistograms, runMuonMatchingHistograms;
  bool runGenMuonHistograms, runGenMuonVertexCollectionHistograms;
  bool runMuonTriggerObjectsHistograms;
  bool runABCDHistograms, runSingleMuonABCDHistograms, runABCDMothersHistograms, runFakesHistograms;
  bool ignoreDimuons, runNminus1Histograms;
  bool runGenLevelResonancesABCD, runGenLevelResonances1D, runGenLevelMothersABCD, runRevertedMatching, runJetEfficiencyMaps;

  auto &config = ConfigManager::GetInstance();

  config.GetValue("runDefaultHistograms", runDefaultHistograms);
  config.GetValue("runLLPTriggerHistograms", runLLPTriggerHistograms);
  config.GetValue("runMETxyHistograms", runMETxyHistograms);
  config.GetValue("runLooseMuonsHistograms", runLooseMuonsHistograms);
  config.GetValue("runDimuonVertexCollectionHistograms", runDimuonVertexCollectionHistograms);
  config.GetValue("runMuonMatchingHistograms", runMuonMatchingHistograms);
  config.GetValue("runGenMuonHistograms", runGenMuonHistograms);
  config.GetValue("runGenMuonVertexCollectionHistograms", runGenMuonVertexCollectionHistograms);
  config.GetValue("runABCDHistograms", runABCDHistograms);
  config.GetValue("runSingleMuonABCDHistograms", runSingleMuonABCDHistograms);
  config.GetValue("runMuonTriggerObjectsHistograms", runMuonTriggerObjectsHistograms);
  config.GetValue("runABCDMothersHistograms", runABCDMothersHistograms);
  config.GetValue("runFakesHistograms", runFakesHistograms);
  config.GetValue("ignoreDimuons", ignoreDimuons);
  config.GetValue("runNminus1Histograms", runNminus1Histograms);
  config.GetValue("runGenLevelResonancesABCD", runGenLevelResonancesABCD);
  config.GetValue("runGenLevelResonances1D", runGenLevelResonances1D);
  config.GetValue("runGenLevelMothersABCD", runGenLevelMothersABCD);
  config.GetValue("runRevertedMatching", runRevertedMatching);
  config.GetValue("runJetEfficiencyMaps", runJetEfficiencyMaps);

  cutFlowManager->RegisterCut("initial");

  auto categories = {"", "Pat", "PatDSA", "DSA"};

  for (string category : categories) {
    ttAlpsCuts->RegisterInitialDimuonCuts(cutFlowManager, category);
    ttAlpsCuts->RegisterDimuonCuts(cutFlowManager, category);
  }

  info() << "Starting event loop..." << endl;
  for (int iEvent = 0; iEvent < eventReader->GetNevents(); iEvent++) {
    auto event = eventReader->GetEvent(iEvent);
    ttalpsObjectsManager->InsertMuonTriggerCollections(event);
    ttalpsObjectsManager->InsertMatchedLooseMuonsCollections(event);
    ttalpsObjectsManager->InsertNonLeadingLooseMuonsCollections(event);
    ttalpsObjectsManager->InsertRevertedMatchedMuonsCollections(event);
    if (!ignoreDimuons) {
      ttalpsObjectsManager->InsertMuonVertexCollection(event);
      ttalpsObjectsManager->InsertBaseLooseMuonVertexCollection(event);
      ttalpsObjectsManager->InsertNminus1VertexCollections(event);
      if (runRevertedMatching) {
        ttalpsObjectsManager->InsertRevertedMatchedDSAMuonVertexCollection(event);
      }
    }
    map<string, double> eventWeights = {{"default", 1.0}};
    eventWeights = asTTAlpsEvent(event)->GetEventWeights();
    histogramsHandler->SetEventWeights(eventWeights);
    
    cutFlowManager->SetEventWeight(eventWeights["default"]);
    if (!ignoreDimuons && !runNminus1Histograms) {
      bool passesDimuonCuts = false;
      for (string category : categories) {
        passesDimuonCuts |= ttAlpsCuts->PassesDimuonCuts(event, cutFlowManager, category);
      }
      if (!passesDimuonCuts) continue;
      ttAlpsCuts->UpdateBestDimuonCut(event,cutFlowManager);
      if (!ttAlpsCuts->PassesDimuonMaxLxyCut(event, cutFlowManager))
        continue;
      if (!ttAlpsCuts->PassesDimuonABCDRegionCut(event, cutFlowManager))
        continue;
    }
    if (runDefaultHistograms) {
      cutFlowManager->UpdateCutFlow("initial");
      ttalpsHistogramsFiller->FillNormCheck();
      ttalpsHistogramsFiller->FillDataCheck(event);
      ttalpsHistogramsFiller->FillDefaultVariables(event);
    }
    if (runMETxyHistograms) {
      ttalpsHistogramsFiller->FillMETPxyHistograms(event);
    }
    if (runJetEfficiencyMaps) {
      ttalpsHistogramsFiller->FillJetEfficiencyMaps(event);
    }
    if (runLooseMuonsHistograms) 
      ttalpsHistogramsFiller->FillCustomTTAlpsVariablesForLooseMuons(event, runRevertedMatching);

    if (runDimuonVertexCollectionHistograms && !ignoreDimuons) 
        ttalpsHistogramsFiller->FillCustomTTAlpsVariablesForMuonVertexCollections(event, runNminus1Histograms, runRevertedMatching, runGenLevelResonances1D);

    if (runMuonTriggerObjectsHistograms) {
      ttalpsHistogramsFiller->FillMuonTriggerObjectsHistograms(event);
    }
    if (runMuonMatchingHistograms) {
      ttalpsObjectsManager->InsertMatchedLooseMuonEfficiencyCollections(event);
      ttalpsHistogramsFiller->FillCustomTTAlpsMuonMatchingVariables(event);
    }
    if (runGenMuonHistograms) {
      ttalpsHistogramsFiller->FillCustomTTAlpsGenMuonVariables(event);
    }
    if (runGenMuonVertexCollectionHistograms) {
      ttalpsHistogramsFiller->FillCustomTTAlpsGenMuonVertexCollectionsVariables(event, runRevertedMatching);
    }

    if (runLLPTriggerHistograms) {
      ttalpsHistogramsFiller->FillTriggerStudyHistograms(event, "NoExtraTrigger");

      if (ttAlpsCuts->PassesSingleMuonTrigger(event)) {
        ttalpsHistogramsFiller->FillTriggerStudyHistograms(event, "SingleMuonTrigger");
      }
      if (ttAlpsCuts->PassesDoubleMuonTrigger(event)) {
        ttalpsHistogramsFiller->FillTriggerStudyHistograms(event, "DoubleMuonTrigger");
      }
      if (ttAlpsCuts->PassesSingleMuonTrigger(event) || ttAlpsCuts->PassesDoubleMuonTrigger(event)) {
        ttalpsHistogramsFiller->FillTriggerStudyHistograms(event, "SingleorDoubleMuonTrigger");
      }
    }
    if (runABCDHistograms) {
      ttalpsHistogramsFiller->FillABCDHistograms(event, runGenLevelResonancesABCD, runGenLevelMothersABCD, runRevertedMatching);
    }
    if (runSingleMuonABCDHistograms) {
      ttalpsHistogramsFiller->FillSingleMuonABCDHistograms(event);
    }
    if (runABCDMothersHistograms) {
      ttalpsHistogramsFiller->FillABCDMothersHistograms(event, runFakesHistograms);
    }
    if (runFakesHistograms) {
      ttalpsHistogramsFiller->FillFakesHistograms(event);
    }
  }

  if (runDefaultHistograms) {
    histogramFiller->FillCutFlow(cutFlowManager);
    for (string category : categories) {
      ttalpsHistogramsFiller->FillDimuonCutFlows(cutFlowManager, category);
    }
  }
  cutFlowManager->Print();
  histogramsHandler->SaveHistograms();

  ttAlpsCuts->PrintDimuonCutFlow(cutFlowManager);

  auto &logger = Logger::GetInstance();
  logger.Print();

  info() << "\nAll done, exitting" << endl;
  _exit(0);
  return 0;
}