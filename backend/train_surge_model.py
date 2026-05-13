from services.surge import train_or_load_model

if __name__ == "__main__":
    model = train_or_load_model()
    print("Surge model ready:", model.__class__.__name__)
