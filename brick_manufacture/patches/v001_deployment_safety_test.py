from brick_manufacture.deployment_manager import deploy_file


def execute():
    result = deploy_file("v001/client_script.json")

    print("Customization deployment v001:", result)
