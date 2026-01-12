import yaml


def read_yaml_file(file_path="./config/config.yaml", config_name=None, element=None):
    with open(file_path, "r", encoding="utf-8") as f:
        config = yaml.load(f, Loader=yaml.FullLoader)
        if element:
            element = element.split(".")
            print("element是" + str(element))

            for i in element:
                config = config[i]
                return config
        if config_name:

            return config[config_name]
        return config


if __name__ == "__main__":
    res = read_yaml_file()
    print("读完的结果2是" + str(res))
