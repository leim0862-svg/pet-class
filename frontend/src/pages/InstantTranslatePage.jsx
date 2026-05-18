import { useReducer, useEffect } from 'react';
import { useAudioRecorder } from '../hooks/useAudioRecorder';
import { usePets } from '../hooks/usePets';
import { analyzeAudio } from '../api';
import AudioRecorder from '../components/AudioRecorder';
import AudioUploader from '../components/AudioUploader';
import AudioPlayer from '../components/AudioPlayer';
import PetSelector from '../components/PetSelector';
import SceneInput from '../components/SceneInput';
import AnalysisResultCard from '../components/AnalysisResultCard';
import FeedbackPanel from '../components/FeedbackPanel';

const initialState = {
  status: 'idle',
  audioBlob: null,
  audioUrl: null,
  audioDuration: 0,
  selectedPet: null,
  sceneText: '',
  analysisResult: null,
  error: null,
};

function reducer(state, action) {
  switch (action.type) {
    case 'START_RECORDING':
      return { ...state, status: 'recording', error: null, audioBlob: null, audioUrl: null, analysisResult: null };
    case 'STOP_RECORDING':
      return { ...state, status: 'recorded', audioBlob: action.blob, audioUrl: action.url, audioDuration: action.duration };
    case 'SET_UPLOADED_AUDIO':
      return { ...state, status: 'recorded', audioBlob: action.blob, audioUrl: action.url, audioDuration: 0, error: null, analysisResult: null };
    case 'START_ANALYZE':
      return { ...state, status: 'analyzing', error: null };
    case 'ANALYZE_SUCCESS':
      return { ...state, status: 'success', analysisResult: action.result };
    case 'ANALYZE_ERROR':
      return { ...state, status: 'error', error: action.error };
    case 'RESET':
      return { ...initialState, selectedPet: state.selectedPet, sceneText: state.sceneText };
    case 'SET_PET':
      return { ...state, selectedPet: action.pet };
    case 'SET_SCENE':
      return { ...state, sceneText: action.text };
    default:
      return state;
  }
}

export default function InstantTranslatePage() {
  const [state, dispatch] = useReducer(reducer, initialState);
  const recorder = useAudioRecorder();
  const { pets, loadPets } = usePets();

  useEffect(() => {
    loadPets();
  }, [loadPets]);

  const handleStartRecording = () => {
    dispatch({ type: 'START_RECORDING' });
    recorder.startRecording();
  };

  const handleStopRecording = () => {
    recorder.stopRecording();
  };

  // Sync recorder state back to reducer after recording stops
  useEffect(() => {
    if (recorder.audioBlob && recorder.audioUrl && state.status === 'recording') {
      // recorder finished
    }
    if (recorder.audioBlob && !recorder.isRecording && state.status === 'recording') {
      dispatch({
        type: 'STOP_RECORDING',
        blob: recorder.audioBlob,
        url: recorder.audioUrl,
        duration: recorder.duration,
      });
    }
  }, [recorder.audioBlob, recorder.isRecording, recorder.audioUrl, recorder.duration, state.status]);

  const handleFileUpload = (file) => {
    const url = URL.createObjectURL(file);
    dispatch({ type: 'SET_UPLOADED_AUDIO', blob: file, url });
  };

  const handleAnalyze = async () => {
    if (!state.audioBlob) return;
    dispatch({ type: 'START_ANALYZE' });
    try {
      const result = await analyzeAudio({
        audioBlob: state.audioBlob,
        petId: state.selectedPet?.id,
        petTypeHint: state.selectedPet?.type,
        sceneText: state.sceneText,
      });
      dispatch({ type: 'ANALYZE_SUCCESS', result });
    } catch (err) {
      dispatch({ type: 'ANALYZE_ERROR', error: err.message });
    }
  };

  const handleReset = () => {
    if (state.audioUrl) URL.revokeObjectURL(state.audioUrl);
    recorder.resetRecording();
    dispatch({ type: 'RESET' });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-2xl font-bold text-gray-800">🐾 宠物语音翻译器</h1>
        <p className="text-gray-500 mt-1">录制或上传宠物的声音，AI 帮你理解它在说什么</p>
      </div>

      {/* Pet Selector */}
      {pets.length > 0 && (
        <PetSelector
          pets={pets}
          selectedPet={state.selectedPet}
          onSelectPet={(pet) => dispatch({ type: 'SET_PET', pet })}
        />
      )}

      {/* Recording / Upload section */}
      {(state.status === 'idle' || state.status === 'recording') && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
          <AudioRecorder
            isRecording={recorder.isRecording}
            duration={recorder.duration}
            onStart={handleStartRecording}
            onStop={handleStopRecording}
            error={recorder.error}
          />

          <div className="mt-6">
            <div className="flex items-center gap-3 my-4">
              <div className="flex-1 h-px bg-gray-200" />
              <span className="text-xs text-gray-400">或者上传音频文件</span>
              <div className="flex-1 h-px bg-gray-200" />
            </div>
            <AudioUploader onFileSelected={handleFileUpload} />
          </div>
        </div>
      )}

      {/* Recorded audio preview */}
      {state.status === 'recorded' && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
          <AudioPlayer src={state.audioUrl} label="已录制的音频" />
          <button
            type="button"
            onClick={handleReset}
            className="text-sm text-gray-500 hover:text-gray-700 transition-colors"
          >
            重新录制 / 上传
          </button>
        </div>
      )}

      {/* Scene input */}
      {(state.status === 'recorded') && (
        <SceneInput
          value={state.sceneText}
          onChange={(text) => dispatch({ type: 'SET_SCENE', text })}
        />
      )}

      {/* Analyze button */}
      {(state.status === 'recorded') && (
        <button
          type="button"
          onClick={handleAnalyze}
          disabled={!state.audioBlob}
          className="w-full py-3 bg-indigo-600 text-white rounded-xl text-base font-semibold hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          开始分析
        </button>
      )}

      {/* Analyzing spinner */}
      {state.status === 'analyzing' && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-12 text-center">
          <div className="animate-spin w-10 h-10 border-3 border-indigo-500 border-t-transparent rounded-full mx-auto" />
          <p className="text-gray-500 mt-4">正在分析宠物的声音...</p>
          <p className="text-gray-400 text-sm mt-1">这可能需要几秒钟</p>
        </div>
      )}

      {/* Error */}
      {state.status === 'error' && state.error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4">
          <p className="text-red-700 text-sm font-medium">分析失败：{state.error}</p>
          <button
            type="button"
            onClick={handleReset}
            className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
          >
            重试
          </button>
        </div>
      )}

      {/* Success: result */}
      {state.status === 'success' && state.analysisResult && (
        <div className="space-y-4">
          <AnalysisResultCard result={state.analysisResult} />
          <FeedbackPanel
            analysisResultId={state.analysisResult.id}
            disabled={false}
          />
          <button
            type="button"
            onClick={handleReset}
            className="w-full py-2.5 bg-gray-100 text-gray-700 rounded-xl text-sm font-medium hover:bg-gray-200 transition-colors"
          >
            开始新的翻译
          </button>
        </div>
      )}
    </div>
  );
}
