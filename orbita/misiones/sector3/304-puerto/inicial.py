def puerto(config):
    try:
        return int(config["puerto"])
    except:
        return 8080
