from dify_plugin import DifyPluginEnv, Plugin

# an answer can take tens of seconds (deep mode: longer)
plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=300))

if __name__ == "__main__":
    plugin.run()
