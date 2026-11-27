import './bridge.js';
import { startGeminiDirector } from './celeste_director.js';

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', startGeminiDirector);
} else {
  startGeminiDirector();
}
