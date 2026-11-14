"""
FRIDAY 2.0 - QLoRA Fine-Tuning Script (Unsloth / Hugging Face SFTTrainer)
Designed to run on Google Colab (Free T4/L4 GPU) or local NVIDIA GPUs.
Fine-tunes Llama-3.1-8B-Instruct or Qwen2.5-7B-Instruct on exported FRIDAY datasets.

Prerequisites:
  pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
  pip install --no-deps trl peft accelerate bitsandbytes
"""

import os
import argparse
from pathlib import Path

def train_friday_model(dataset_path: str, model_name: str = "unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit", output_dir: str = "friday_lora_model"):
    try:
        from unsloth import FastLanguageModel
        import torch
        from trl import SFTTrainer
        from transformers import TrainingArguments
        from datasets import load_dataset
    except ImportError:
        print("[!] Unsloth or dependencies not installed. Please install via:")
        print('    pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"')
        print("    pip install --no-deps trl peft accelerate bitsandbytes")
        return

    max_seq_length = 2048
    dtype = None  # None for auto detection
    load_in_4bit = True

    print(f"[*] Loading base model: {model_name}...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=max_seq_length,
        dtype=dtype,
        load_in_4bit=load_in_4bit,
    )

    print("[*] Adding LoRA adapters...")
    model = FastLanguageModel.get_peft_model(
        model,
        r=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=16,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=3407,
    )

    print(f"[*] Loading dataset from {dataset_path}...")
    dataset = load_dataset("json", data_files=dataset_path, split="train")

    def formatting_prompts_func(examples):
        instructions = examples["instruction"]
        inputs = examples["input"]
        outputs = examples["output"]
        texts = []
        for instruction, inp, output in zip(instructions, inputs, outputs):
            text = f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\nYou are FRIDAY 2.0, the personal executive AI assistant for Keertivaas.<|eot_id|><|start_header_id|>user<|end_header_id|>\n{instruction}\n\n{inp}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n{output}<|eot_id|>"
            texts.append(text)
        return {"text": texts}

    dataset = dataset.map(formatting_prompts_func, batched=True)

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=max_seq_length,
        dataset_num_proc=2,
        packing=False,
        args=TrainingArguments(
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            warmup_steps=5,
            max_steps=60,
            learning_rate=2e-4,
            fp16=not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_bf16_supported(),
            logging_steps=1,
            optim="adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="linear",
            seed=3407,
            output_dir="outputs",
        ),
    )

    print("[*] Starting QLoRA fine-tuning...")
    trainer.train()

    print(f"[OK] Training complete. Saving LoRA adapters to {output_dir}...")
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    print(f"[OK] Saved model to {output_dir}. Ready for local Ollama / vLLM export.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FRIDAY 2.0 QLoRA Fine-Tuning Pipeline")
    parser.add_argument("--dataset", default="data/training_data.jsonl", help="Path to JSONL dataset")
    parser.add_argument("--model", default="unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit", help="Base model")
    parser.add_argument("--output", default="friday_lora_model", help="Directory to save LoRA adapters")
    args = parser.parse_args()

    train_friday_model(args.dataset, args.model, args.output)

