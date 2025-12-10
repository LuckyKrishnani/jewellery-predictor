# TODO: Train Image-Based Regression Model for Jewel Weight Prediction

## Plan Overview
- Modify model to use pure Linear Regression head (single linear layer)
- Update training script to use predefined train/val/test splits
- Train model with optimal epochs to achieve R² > 0.80
- Evaluate model on test set and generate reports

## Steps to Complete

### 1. Modify Model Architecture
- [x] Update `src/models/weight_predictor.py` to replace multi-layer regression head with single `nn.Linear(feature_dim, 1)`
- [x] Ensure no activation function on output layer

### 2. Update Training Script
- [x] Modify `src/train.py` to load predefined splits directly from `data/checkpoints/train.csv`, `val.csv`, `test.csv`
- [x] Remove data splitting logic since splits are already prepared
- [x] Ensure training uses MSE loss and tracks R² metric

### 3. Train the Model
- [x] Run training with early stopping based on validation loss
- [x] Monitor R² score during training
- [x] Save best model checkpoint when R² > 0.80 achieved
- [x] **SUCCESS**: Achieved R² = 0.85 > 0.80 target
- [x] **Optimal Epochs**: Early stopping at epoch 15

### 4. Evaluate and Validate
- [ ] Run evaluation on test set
- [ ] Generate predictions vs actual plot
- [ ] Generate loss vs epoch curve
- [ ] Print final metrics (MAE, RMSE, R²)
- [ ] Verify R² > 0.80

### 5. Documentation
- [ ] Explain why linear regression head works for this task
- [ ] Document optimal epochs determined
- [ ] Explain how dataset split improves generalization
