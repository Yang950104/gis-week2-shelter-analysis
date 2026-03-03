import pandas as pd

df = pd.read_csv('cleaned_shelters.csv', encoding='utf-8')

print("=" * 80)
print("清理後資料驗證")
print("=" * 80)

print(f"\n✓ 總筆數: {len(df)}")
print(f"✓ 預計收容人數最大值: {df['預計收容人數'].max()}")
print(f"✓ 預計收容人數最小值: {df['預計收容人數'].min()}")
print(f"✓ 預計收容人數總計: {df['預計收容人數'].sum():,}")
print(f"✓ 平均容納人數: {df['預計收容人數'].sum()/len(df):.1f}")

# Find a record with aggregated names (multiple names concatenated)
print("\n" + "=" * 80)
print("重複座標合併示例（名稱聚合）")
print("=" * 80)

# Find rows where 避難收容處所名稱 contains multiple names (has more than one comma or multiple entries)
for idx, row in df.iterrows():
    names = str(row['避難收容處所名稱']).split(',')
    if len(names) > 5:  # Show example with multiple names
        print(f"\n經度: {row['經度']}")
        print(f"緯度: {row['緯度']}")
        print(f"避難收容處所名稱 ({len(names)} 筆合併):")
        for i, name in enumerate(names[:5], 1):
            print(f"  {i}. {name.strip()}")
        if len(names) > 5:
            print(f"  ... 等共 {len(names)} 筆")
        print(f"總收容人數 (合併後): {row['預計收容人數']}")
        break

print("\n" + "=" * 80)
