import { App } from '@modelcontextprotocol/ext-apps';

if (window.parent !== window) {
  try {
    const app = new App({ name: 'gemini-intro', version: '1.0.0' }, {});
    app.ontoolinput = () => {};
    app.ontoolresult = () => {};
    app.connect().catch(() => {});
  } catch (e) {
    /* ignore standalone browser mode */
  }
}
