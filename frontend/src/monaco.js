import * as monaco from 'monaco-editor/editor/editor.api'
import { loader } from '@monaco-editor/react'
import editorWorker from 'monaco-editor/editor/editor.worker?worker'
import { conf as pythonConfiguration, language as pythonLanguage } from 'monaco-editor/languages/definitions/python/python'
import { conf as javascriptConfiguration, language as javascriptLanguage } from 'monaco-editor/languages/definitions/javascript/javascript'

self.MonacoEnvironment = {
  getWorker() {
    return new editorWorker()
  },
}

monaco.languages.register({ id: 'python', extensions: ['.py'], aliases: ['Python'] })
monaco.languages.setLanguageConfiguration('python', pythonConfiguration)
monaco.languages.setMonarchTokensProvider('python', pythonLanguage)

monaco.languages.register({ id: 'javascript', extensions: ['.js', '.jsx', '.mjs'], aliases: ['JavaScript', 'JS'] })
monaco.languages.setLanguageConfiguration('javascript', javascriptConfiguration)
monaco.languages.setMonarchTokensProvider('javascript', javascriptLanguage)

loader.config({ monaco })

export default monaco
